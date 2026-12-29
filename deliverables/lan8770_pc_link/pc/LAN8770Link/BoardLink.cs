using System;
using System.Collections.Concurrent;
using System.Diagnostics;
using System.IO;
using System.IO.Ports;
using System.Linq;
using System.Text;
using System.Threading;

namespace Lan8770Link
{
    internal sealed class LinkException : Exception
    {
        public LinkException(string message, Exception inner = null) : base(message, inner) { }
    }

    internal sealed class TestResult
    {
        public int Requested, Sent, Ok, Retries;
        public double AverageRttMs, Kbps;
        public string LastError = "";
        public int Failed { get { return Sent - Ok; } }
        public bool Passed { get { return Ok == Requested; } }

        public override string ToString()
        {
            return string.Format("성공 {0}/{1}, 실패 {2}, 재전송 {3}, 평균 왕복 {4:F1} ms, {5:F1} kbit/s",
                       Ok, Sent, Failed, Retries, AverageRttMs, Kbps)
                 + (LastError.Length > 0 ? " / 마지막 오류: " + LastError : "");
        }
    }

    /// <summary>
    /// 보드 하나와의 시리얼 연결. 이벤트는 모두 수신 스레드에서 발생하므로
    /// 화면을 직접 바꾸지 말고 큐에 넣어 화면 스레드에서 처리한다.
    /// </summary>
    internal sealed class BoardLink : IDisposable
    {
        public event Action<string> TextReceived = delegate { };
        public event Action<bool> TestReceived = delegate { };       // 값: 내용이 맞는지
        public event Action<BoardStatus> StatusReceived = delegate { };
        public event Action<string> Lost = delegate { };             // 케이블 분리 등으로 포트가 끊김

        private const int AckReply = -1;
        private const int Tries = 3;

        private readonly SerialPort port;
        private readonly Stream stream;
        private readonly Thread reader;
        private readonly object writeLock = new object(), sendLock = new object();
        private readonly ConcurrentDictionary<ushort, BlockingCollection<int>> waiting =
            new ConcurrentDictionary<ushort, BlockingCollection<int>>();
        private volatile bool alive = true;
        private int retries;
        private ushort seq;
        private int lastRxSeq = -1;

        /// <summary>포트를 연다. 실패하면 IsPortError가 참인 예외가 난다. 이벤트 연결 뒤 Start()를 부른다.</summary>
        public BoardLink(string portName, int baudRate)
        {
            port = new SerialPort(portName, baudRate, Parity.None, 8, StopBits.One)
            {
                ReadTimeout = 100, WriteTimeout = 2000, ReadBufferSize = 65536
            };
            port.Open();
            stream = port.BaseStream;
            // USB를 뽑으면 .NET Framework의 SerialStream 종료자가 예외를 내 프로그램이 꺼질 수 있어 막는다
            GC.SuppressFinalize(stream);
            port.DiscardInBuffer();
            seq = (ushort)new Random(Guid.NewGuid().GetHashCode()).Next(1, 0x10000);
            reader = new Thread(ReadLoop) { IsBackground = true, Name = "수신 " + portName };
        }

        public void Start() { reader.Start(); }

        public void Dispose()
        {
            alive = false;
            if (reader.IsAlive && Thread.CurrentThread != reader) reader.Join(1000);
            try { port.Dispose(); }
            catch (Exception e) when (IsPortError(e)) { }
        }

        public static bool IsPortError(Exception e)
        {
            return e is IOException || e is UnauthorizedAccessException || e is InvalidOperationException
                || e is TimeoutException || e is ArgumentException;
        }

        private void Write(byte[] frame)
        {
            try { lock (writeLock) stream.Write(frame, 0, frame.Length); }
            catch (Exception e) when (IsPortError(e)) { throw new LinkException("시리얼 쓰기 실패: " + e.Message, e); }
        }

        private void ReadLoop()
        {
            var parser = new FrameParser();
            var buf = new byte[4096];
            while (alive)
            {
                try
                {
                    int n;
                    try { n = stream.Read(buf, 0, buf.Length); }
                    catch (TimeoutException) { continue; }           // 받은 데이터 없음
                    foreach (var f in parser.Feed(buf, n)) Handle(f);
                }
                catch (Exception e) when (e is LinkException || IsPortError(e))
                {
                    if (!alive) return;
                    alive = false;
                    Lost(e.Message);
                }
            }
        }

        private void Handle(Frame f)
        {
            switch (f.Type)
            {
                case FrameType.Ack:
                case FrameType.Nak:
                    BlockingCollection<int> q;
                    if (waiting.TryGetValue(f.Seq, out q))
                        q.Add(f.Type == FrameType.Ack ? AckReply : f.Payload.Length > 0 ? f.Payload[0] : 0);
                    break;

                case FrameType.Status:
                    var s = BoardStatus.Parse(f.Payload);
                    if (s != null) StatusReceived(s);
                    break;

                case FrameType.Text:
                case FrameType.Test:
                    Write(Protocol.Encode(FrameType.Ack, f.Seq, new byte[0]));
                    if (f.Seq == lastRxSeq) return;                  // ACK가 유실되어 다시 온 프레임
                    lastRxSeq = f.Seq;
                    if (f.Type == FrameType.Text) TextReceived(Encoding.UTF8.GetString(f.Payload));
                    else TestReceived(Protocol.IsTestPayloadValid(f.Payload));
                    break;
            }
        }

        public void RequestStatus() { Write(Protocol.Encode(FrameType.StatusRequest, 0, new byte[0])); }

        /// <summary>보내고 상대 PC의 ACK를 기다린다. 왕복 시간(ms)을 돌려준다.</summary>
        private double Send(FrameType type, byte[] payload)
        {
            lock (sendLock)
            {
                seq = (ushort)(seq % 0xFFFF + 1);
                byte[] frame = Protocol.Encode(type, seq, payload);
                int timeout = 500 + 3 * frame.Length * 10 * 1000 / port.BaudRate;
                var q = new BlockingCollection<int>();
                waiting[seq] = q;
                try
                {
                    for (int n = 0; n < Tries; n++)
                    {
                        if (!alive) throw new LinkException("포트 연결이 끊김");
                        if (n > 0) retries++;
                        var sw = Stopwatch.StartNew();
                        Write(frame);
                        int reply;
                        if (!q.TryTake(out reply, timeout)) continue;
                        if (reply == AckReply) return sw.Elapsed.TotalMilliseconds;
                        throw new LinkException(reply == 1 ? "T1 링크가 끊겨 있음"
                                              : reply == 2 ? "보드의 이더넷 송신 실패" : "NAK " + reply);
                    }
                    throw new LinkException(Tries + "번 보냈지만 상대 PC의 응답이 없음");
                }
                finally { waiting.TryRemove(seq, out q); }
            }
        }

        /// <summary>긴 글은 글자가 잘리지 않게 나누어 보낸다. 왕복 시간 합(ms)을 돌려준다.</summary>
        public double SendText(string text)
        {
            double rtt = 0;
            int start = 0, bytes = 0;
            for (int i = 0; i < text.Length;)
            {
                int chars = char.IsSurrogatePair(text, i) ? 2 : 1;   // 이모지는 char 2개
                int size = Encoding.UTF8.GetByteCount(text.Substring(i, chars));
                if (bytes + size > Protocol.MaxPayload)
                {
                    rtt += Send(FrameType.Text, Encoding.UTF8.GetBytes(text.Substring(start, i - start)));
                    start = i;
                    bytes = 0;
                }
                bytes += size;
                i += chars;
            }
            return rtt + Send(FrameType.Text, Encoding.UTF8.GetBytes(text.Substring(start)));
        }

        /// <summary>시험 데이터를 count번 보낸다. progress에는 보낸 횟수를 알리고, stop이 참이면 멈춘다.</summary>
        public TestResult RunTest(int count, int size, Action<int> progress, Func<bool> stop)
        {
            var r = new TestResult { Requested = count };
            int before = retries;
            double rtt = 0;
            var sw = Stopwatch.StartNew();
            while (r.Sent < count && alive && !stop())
            {
                try
                {
                    rtt += Send(FrameType.Test, Protocol.MakeTestPayload((uint)r.Sent, size));
                    r.Ok++;
                }
                catch (LinkException e) { r.LastError = e.Message; }
                r.Sent++;
                progress(r.Sent);
            }
            double sec = sw.Elapsed.TotalSeconds;
            r.Retries = retries - before;
            r.AverageRttMs = r.Ok > 0 ? rtt / r.Ok : 0;
            r.Kbps = sec > 0 ? r.Ok * (double)size * 8 / sec / 1000 : 0;
            return r;
        }

        /// <summary>COM2가 COM10보다 앞에 오도록 정렬한 포트 목록</summary>
        public static string[] PortNames()
        {
            return SerialPort.GetPortNames().Distinct().OrderBy(p => p.Length).ThenBy(p => p).ToArray();
        }
    }
}
