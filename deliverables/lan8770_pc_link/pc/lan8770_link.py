#!/usr/bin/env python3
"""LAN8770 링크 시험 프로그램: PC -> 보드 A -> 100BASE-T1 -> 보드 B -> PC (양방향)

  화면:       python lan8770_link.py
  자동 시험:  python lan8770_link.py --selftest COM5 COM6 --count 100 --size 256

필요: Python 3.8 이상, pip install pyserial
"""
import argparse
import queue
import random
import struct
import sys
import threading
import time

import serial
from serial.tools import list_ports

SOF = b"\xA5\x5A"
MAX_PAYLOAD = 1024
T_TEXT, T_ACK, T_TEST = 0x01, 0x02, 0x03
T_STATUS_REQ, T_STATUS, T_NAK = 0x10, 0x11, 0x12
NAK_TEXT = {1: "T1 링크가 끊겨 있음", 2: "보드의 이더넷 송신 실패"}
ERR_TEXT = {0: "정상", 1: "PHY 응답 없음 (MDIO, 리셋, 3.3 V 확인)",
            2: "ETH 초기화 실패 (PA1의 50 MHz REF_CLK 확인)", 3: "펌웨어 초기화 오류"}
STATUS = struct.Struct("<4B9I")
STATUS_KEYS = ("version link phy_addr err phy_id uptime_ms uart_rx uart_err "
               "eth_tx eth_rx eth_err drop mac_crc_err").split()


def crc16(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021 if c & 0x8000 else c << 1) & 0xFFFF
    return c


def encode(ftype, seq, payload=b""):
    body = struct.pack("<BHH", ftype, seq, len(payload)) + payload
    return SOF + body + struct.pack("<H", crc16(body))


class Parser:
    """바이트 흐름에서 프레임을 꺼낸다. CRC가 틀리면 1바이트 뒤부터 다시 찾는다."""

    def __init__(self):
        self.buf = bytearray()
        self.errors = 0

    def feed(self, data):
        self.buf += data
        out = []
        while True:
            i = self.buf.find(SOF)
            if i < 0:
                del self.buf[:-1]          # 마지막 1바이트는 SOF의 앞부분일 수 있다
                return out
            del self.buf[:i]
            if len(self.buf) < 7:
                return out
            ftype, seq, n = struct.unpack_from("<BHH", self.buf, 2)
            if n > MAX_PAYLOAD:
                del self.buf[:1]
                continue
            if len(self.buf) < 9 + n:
                return out
            body = bytes(self.buf[2:7 + n])
            if crc16(body) != struct.unpack_from("<H", self.buf, 7 + n)[0]:
                self.errors += 1
                del self.buf[:1]
                continue
            out.append((ftype, seq, body[5:]))
            del self.buf[:9 + n]


def test_payload(index, size):
    return struct.pack("<I", index) + bytes((index + i) & 0xFF for i in range(size - 4))


def test_ok(p):
    return len(p) >= 4 and p == test_payload(struct.unpack_from("<I", p)[0], len(p))


class LinkError(Exception):
    pass


class Link:
    """보드 하나와의 시리얼 연결. on_event(종류, 값)은 수신 스레드에서 호출된다.

    종류: "text" 문자열 / "test" 정상 여부 / "status" dict / "lost" 오류 문구
    """

    def __init__(self, port, baud=115200, on_event=lambda kind, value: None):
        self.on_event = on_event
        self.baud = baud
        self.ser = serial.Serial(port, baud, timeout=0.05, write_timeout=2)
        self.ser.reset_input_buffer()
        self.seq = random.randrange(1, 0x10000)
        self.last_rx_seq = None
        self.reply = {}                    # seq -> Queue(ACK/NAK)
        self.wlock = threading.Lock()
        self.slock = threading.Lock()
        self.retries = 0
        self.alive = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def close(self):
        self.alive = False
        if threading.current_thread() is not self.thread:
            self.thread.join(1)
        self.ser.close()

    def _write(self, frame):
        try:
            with self.wlock:
                self.ser.write(frame)
        except (serial.SerialException, OSError) as e:
            raise LinkError(f"시리얼 쓰기 실패: {e}") from e

    def _run(self):
        parser = Parser()
        while self.alive:
            try:
                data = self.ser.read(self.ser.in_waiting or 1)
                for frame in parser.feed(data):
                    self._handle(*frame)
            except (serial.SerialException, OSError, TypeError, LinkError) as e:
                if self.alive:
                    self.alive = False
                    self.on_event("lost", str(e))
                return

    def _handle(self, ftype, seq, payload):
        if ftype in (T_ACK, T_NAK):
            q = self.reply.get(seq)
            if q:
                q.put(None if ftype == T_ACK else payload[0] if payload else 0)
        elif ftype == T_STATUS and len(payload) == STATUS.size:
            self.on_event("status", dict(zip(STATUS_KEYS, STATUS.unpack(payload))))
        elif ftype in (T_TEXT, T_TEST):
            self._write(encode(T_ACK, seq))
            if seq == self.last_rx_seq:    # ACK가 유실되어 다시 온 프레임
                return
            self.last_rx_seq = seq
            if ftype == T_TEXT:
                self.on_event("text", payload.decode("utf-8", "replace"))
            else:
                self.on_event("test", test_ok(payload))

    def request_status(self):
        self._write(encode(T_STATUS_REQ, 0))

    def send(self, ftype, payload, tries=3):
        """보내고 상대 PC의 ACK를 기다린다. 왕복 시간(초)을 돌려준다."""
        with self.slock:
            self.seq = self.seq % 0xFFFF + 1
            seq, q = self.seq, queue.Queue()
            self.reply[seq] = q
            frame = encode(ftype, seq, payload)
            timeout = 0.5 + 3 * len(frame) * 10 / self.baud
            try:
                for n in range(tries):
                    if n:
                        self.retries += 1
                    t0 = time.perf_counter()
                    self._write(frame)
                    try:
                        why = q.get(timeout=timeout)
                    except queue.Empty:
                        continue
                    if why is None:
                        return time.perf_counter() - t0
                    raise LinkError(NAK_TEXT.get(why, f"NAK {why}"))
                raise LinkError(f"{tries}번 보냈지만 상대 PC의 응답이 없음")
            finally:
                del self.reply[seq]

    def send_text(self, text):
        """긴 글은 UTF-8 글자가 잘리지 않게 나누어 보낸다."""
        rtt, part = 0.0, b""
        for ch in text:
            b = ch.encode("utf-8", "replace")
            if len(part) + len(b) > MAX_PAYLOAD:
                rtt += self.send(T_TEXT, part)
                part = b""
            part += b
        return rtt + self.send(T_TEXT, part)

    def run_test(self, count, size, progress=lambda done, ok: None, stop=lambda: False):
        """시험 데이터를 count번 보낸다. 결과 dict를 돌려준다."""
        size = max(4, min(MAX_PAYLOAD, size))
        ok, rtts, error, r0, t0 = 0, [], "", self.retries, time.perf_counter()
        done = 0
        for i in range(count):
            if stop() or not self.alive:
                break
            try:
                rtts.append(self.send(T_TEST, test_payload(i, size)))
                ok += 1
            except LinkError as e:
                error = str(e)
            done += 1
            progress(done, ok)
        dt = time.perf_counter() - t0
        return {"sent": done, "ok": ok, "fail": done - ok, "retries": self.retries - r0,
                "rtt_ms": 1000 * sum(rtts) / len(rtts) if rtts else 0.0,
                "kbps": ok * size * 8 / dt / 1000 if dt else 0.0, "error": error}


def result_text(r):
    s = (f"성공 {r['ok']}/{r['sent']}, 실패 {r['fail']}, 재전송 {r['retries']}, "
         f"평균 왕복 {r['rtt_ms']:.1f} ms, {r['kbps']:.1f} kbit/s")
    return s + (f" / 마지막 오류: {r['error']}" if r["error"] else "")


def status_text(s):
    if s["err"]:
        return ERR_TEXT.get(s["err"], f"오류 {s['err']}")
    return (f"T1 링크 {'연결' if s['link'] else '끊김'}  |  PHY {s['phy_addr']}번, ID {s['phy_id']:08X}\n"
            f"T1 송신 {s['eth_tx']} / 수신 {s['eth_rx']} / 오류 {s['eth_err']}  |  "
            f"MAC CRC 오류 {s['mac_crc_err']}  |  시리얼 오류 {s['uart_err']}  |  버림 {s['drop']}")


# ---------------------------------------------------------------- 자동 시험
def selftest(port_a, port_b, baud, count, size):
    links, got, stat = {}, {"A": [], "B": []}, {}

    def handler(name):
        def f(kind, value):
            if kind == "status":
                stat[name] = value
            else:
                got[name].append((kind, value))
        return f

    failed = False
    try:
        for name, port in (("A", port_a), ("B", port_b)):
            links[name] = Link(port, baud, handler(name))
        end = time.time() + 5
        while time.time() < end and not all(stat.get(n, {}).get("link") for n in "AB"):
            for l in links.values():
                l.request_status()
            time.sleep(0.2)
        for n in "AB":
            print(f"[보드 {n}] " + (status_text(stat[n]) if n in stat else "상태 응답 없음 (포트, 속도, 전원 확인)"))
        for tx, rx in (("A", "B"), ("B", "A")):
            msg = f"안녕하세요, {tx}에서 {rx}로 보냅니다."
            try:
                links[tx].send_text(msg)
                r = links[tx].run_test(count, size)
                time.sleep(0.1)
                bad = sum(k == "test" and not v for k, v in got[rx])
                n = sum(k == "test" for k, v in got[rx])
                good = ("text", msg) in got[rx] and r["ok"] == count == n and bad == 0
                print(f"[{tx} -> {rx}] {'합격' if good else '불합격'}: {result_text(r)}, 상대 수신 {n}, 내용 불일치 {bad}")
            except LinkError as e:
                good = False
                print(f"[{tx} -> {rx}] 불합격: {e}")
            failed |= not good
    except serial.SerialException as e:
        print(f"포트를 열 수 없음: {e}")
        return 1
    finally:
        for l in links.values():
            l.close()
    print("전체 결과:", "불합격" if failed else "합격")
    return int(failed)


# ---------------------------------------------------------------- 화면
def gui(ports=(), baud=115200):
    import tkinter as tk
    from tkinter import filedialog, ttk
    from tkinter.scrolledtext import ScrolledText

    root = tk.Tk()
    root.title("LAN8770 링크 시험")
    root.minsize(1120, 600)
    ttk.Style().theme_use("clam" if sys.platform.startswith("linux") else ttk.Style().theme_use())

    class Panel(ttk.LabelFrame):
        def __init__(self, master, name, port=""):
            super().__init__(master, text=f" 보드 {name} ", padding=10)
            self.link, self.q, self.busy, self.stop = None, queue.Queue(), False, False
            self.rx_ok = self.rx_bad = 0
            self.last_status = 0.0
            self.columnconfigure(0, weight=1)
            self.rowconfigure(2, weight=1)

            top = ttk.Frame(self)
            top.grid(sticky="ew")
            top.columnconfigure(0, weight=1)
            self.port = ttk.Combobox(top, width=16, postcommand=self.refresh)
            self.port.set(port)
            self.port.grid(row=0, column=0, sticky="ew")
            self.baud = ttk.Combobox(top, width=8, values=("115200", "230400", "460800", "921600"))
            self.baud.set(str(baud))
            self.baud.grid(row=0, column=1, padx=6)
            self.btn = ttk.Button(top, text="연결", command=self.toggle)
            self.btn.grid(row=0, column=2)

            self.status = ttk.Label(self, text="포트를 고르고 연결하세요.\n", foreground="#555")
            self.status.grid(row=1, sticky="ew", pady=8)

            self.log = ScrolledText(self, height=16, width=50, state="disabled", wrap="word")
            self.log.grid(row=2, sticky="nsew")
            for tag, color in (("tx", "#0b4f8a"), ("rx", "#0a6b3d"), ("err", "#b00020"), ("info", "#555555")):
                self.log.tag_config(tag, foreground=color)

            row = ttk.Frame(self)
            row.grid(row=3, sticky="ew", pady=(8, 4))
            row.columnconfigure(0, weight=1)
            self.entry = ttk.Entry(row)
            self.entry.grid(row=0, column=0, sticky="ew")
            self.entry.bind("<Return>", lambda e: self.send_text())
            self.b_send = ttk.Button(row, text="보내기", command=self.send_text)
            self.b_send.grid(row=0, column=1, padx=(6, 0))

            row = ttk.Frame(self)
            row.grid(row=4, sticky="ew")
            self.count, self.size = tk.StringVar(value="100"), tk.StringVar(value="256")
            for i, (t, v, hi) in enumerate((("횟수", self.count, 100000), ("바이트", self.size, MAX_PAYLOAD))):
                ttk.Label(row, text=t).grid(row=0, column=2 * i, padx=(0 if i == 0 else 8, 4))
                ttk.Spinbox(row, from_=1 if i == 0 else 4, to=hi, width=7, textvariable=v).grid(row=0, column=2 * i + 1)
            self.b_test = ttk.Button(row, text="반복 시험", command=self.test)
            self.b_test.grid(row=0, column=4, padx=8)
            ttk.Button(row, text="기록 저장", command=self.save).grid(row=0, column=5)
            self.after(50, self.poll)

        def refresh(self):
            self.port["values"] = [p.device for p in list_ports.comports()]

        def write(self, text, tag="info"):
            self.log["state"] = "normal"
            self.log.insert("end", f"{time.strftime('%H:%M:%S')}  {text}\n", tag)
            self.log["state"] = "disabled"
            self.log.see("end")

        def toggle(self):
            if self.link:
                self.disconnect("연결을 끊었습니다.")
                return
            try:
                self.link = Link(self.port.get().strip(), int(self.baud.get()),
                                 lambda k, v: self.q.put((k, v)))
            except (serial.SerialException, ValueError, OSError) as e:
                self.write(f"포트를 열 수 없음: {e}", "err")
                return
            self.btn["text"] = "끊기"
            self.last_status = time.time()
            self.write(f"{self.port.get()} 연결")

        def disconnect(self, why, tag="info"):
            link, self.link, self.stop = self.link, None, True
            if link:
                link.close()
            self.btn["text"] = "연결"
            self.status["text"] = "연결 안 됨\n"
            self.write(why, tag)

        def job(self, func):
            if not self.link:
                self.write("먼저 포트를 연결하세요.", "err")
                return
            if self.busy:
                self.write("앞의 전송이 끝난 뒤 다시 누르세요.", "err")
                return
            self.busy, self.stop, link = True, False, self.link

            def run():
                try:
                    func(link)
                except LinkError as e:
                    self.q.put(("log", (f"전송 실패: {e}", "err")))
                finally:
                    self.q.put(("done", None))
            threading.Thread(target=run, daemon=True).start()

        def send_text(self):
            text = self.entry.get()
            if not text:
                return

            def f(link):
                rtt = link.send_text(text)
                self.q.put(("log", (f"보냄 → {text}   (상대 수신 확인 {rtt * 1000:.0f} ms)", "tx")))
                self.q.put(("clear", text))
            self.job(f)

        def test(self):
            if self.busy:
                self.stop = True
                return
            try:
                count, size = int(self.count.get()), int(self.size.get())
                if count < 1 or not 4 <= size <= MAX_PAYLOAD:
                    raise ValueError
            except ValueError:
                self.write(f"횟수는 1 이상, 바이트는 4~{MAX_PAYLOAD} 사이로 넣으세요.", "err")
                return

            def f(link):
                r = link.run_test(count, size, lambda d, ok: self.q.put(("progress", (d, count))), lambda: self.stop)
                self.q.put(("log", ("반복 시험 결과: " + result_text(r), "tx" if r["ok"] == count else "err")))
            self.job(f)

        def save(self):
            path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("텍스트", "*.txt")])
            if path:
                with open(path, "w", encoding="utf-8") as fp:
                    fp.write(self.log.get("1.0", "end"))

        def poll(self):
            try:
                while True:
                    kind, v = self.q.get_nowait()
                    if kind == "text":
                        self.write(f"받음 ← {v}", "rx")
                    elif kind == "test":
                        self.rx_ok += v
                        self.rx_bad += not v
                        n = self.rx_ok + self.rx_bad
                        if not v:
                            self.write("시험 데이터 내용 불일치", "err")
                        elif n % 100 == 0:
                            self.write(f"시험 데이터 누적 수신 {n}, 불일치 {self.rx_bad}", "rx")
                    elif kind == "status":
                        self.last_status = time.time()
                        s = status_text(v)
                        self.status["text"] = s if "\n" in s else s + "\n"
                        self.status["foreground"] = "#0a6b3d" if v["link"] and not v["err"] else "#b00020"
                    elif kind == "log":
                        self.write(*v)
                    elif kind == "clear" and self.entry.get() == v:
                        self.entry.delete(0, "end")
                    elif kind == "progress":
                        self.b_test["text"] = f"중지 {v[0]}/{v[1]}"
                    elif kind == "done":
                        self.busy = False
                        self.b_test["text"] = "반복 시험"
                    elif kind == "lost" and self.link:
                        self.disconnect(f"포트 연결이 끊김: {v}", "err")
            except queue.Empty:
                pass
            if self.link and time.time() - self.last_status > 3:
                self.status["text"] = "보드 응답 없음: 전원, 포트, 통신 속도를 확인하세요.\n"
                self.status["foreground"] = "#b00020"
            self.after(50, self.poll)

        def ask_status(self):
            if self.link:
                try:
                    self.link.request_status()
                except LinkError:
                    pass
            self.after(1000, self.ask_status)

    root.columnconfigure((0, 1), weight=1, uniform="p")
    root.rowconfigure(0, weight=1)
    panels = []
    for i, name in enumerate("AB"):
        p = Panel(root, name, ports[i] if i < len(ports) else "")
        p.grid(row=0, column=i, sticky="nsew", padx=8, pady=8)
        p.ask_status()
        panels.append(p)
        if p.port.get():
            p.toggle()
    ttk.Label(root, text="PC 한 대에 두 보드를 모두 연결하면 양쪽을 쓰고, PC가 두 대면 각 PC에서 한쪽만 연결하세요."
              ).grid(row=1, columnspan=2, pady=(0, 8))
    root.panels = panels
    return root


def main():
    ap = argparse.ArgumentParser(description="LAN8770 링크 시험 프로그램")
    ap.add_argument("ports", nargs="*", help="화면을 열면서 바로 연결할 포트 (최대 2개)")
    ap.add_argument("--selftest", nargs=2, metavar=("포트A", "포트B"), help="화면 없이 양방향 자동 시험")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--count", type=int, default=100)
    ap.add_argument("--size", type=int, default=256, help=f"4~{MAX_PAYLOAD} 바이트")
    a = ap.parse_args()
    if a.selftest:
        if a.count < 1 or not 4 <= a.size <= MAX_PAYLOAD:
            ap.error(f"--count는 1 이상, --size는 4~{MAX_PAYLOAD}")
        return selftest(*a.selftest, a.baud, a.count, a.size)
    gui(a.ports[:2], a.baud).mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
