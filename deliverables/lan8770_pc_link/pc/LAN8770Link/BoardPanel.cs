using System;
using System.Collections.Concurrent;
using System.Drawing;
using System.IO;
using System.Text;
using System.Threading;
using System.Windows.Forms;

namespace Lan8770Link
{
    /// <summary>
    /// 보드 하나의 연결, 상태, 송수신 화면. 통신 스레드는 할 일을 inbox에 넣고
    /// 화면 타이머가 꺼내 실행하므로, 화면 부품은 화면 스레드에서만 바뀐다.
    /// </summary>
    internal sealed class BoardPanel : GroupBox
    {
        private static readonly Color Sent = Color.FromArgb(0x0B, 0x4F, 0x8A), Received = Color.FromArgb(0x0A, 0x6B, 0x3D),
                                      Bad = Color.FromArgb(0xB0, 0x00, 0x20), Info = Color.FromArgb(0x55, 0x55, 0x55);
        private const int MaxLogLines = 5000;

        private readonly ComboBox port = new ComboBox { Dock = DockStyle.Fill };
        private readonly ComboBox baud = new ComboBox { Width = 80, Anchor = AnchorStyles.Left };
        private readonly Button connect = MakeButton("연결");
        private readonly Label status = new Label { Dock = DockStyle.Fill, ForeColor = Info, Text = "포트를 고르고 연결하세요." };
        private readonly RichTextBox log = new RichTextBox { Dock = DockStyle.Fill, ReadOnly = true, BackColor = Color.White, HideSelection = false, DetectUrls = false };
        private readonly TextBox entry = new TextBox { Dock = DockStyle.Fill };
        private readonly Button send = MakeButton("보내기");
        private readonly NumericUpDown count = new NumericUpDown { Minimum = 1, Maximum = 100000, Value = 100, Width = 74 };
        private readonly NumericUpDown size = new NumericUpDown { Minimum = 4, Maximum = Protocol.MaxPayload, Value = 256, Width = 64 };
        private readonly Button test = MakeButton("반복 시험");
        private readonly Button save = MakeButton("기록 저장");
        private readonly System.Windows.Forms.Timer timer = new System.Windows.Forms.Timer { Interval = 50 };

        private readonly ConcurrentQueue<Action> inbox = new ConcurrentQueue<Action>();
        private BoardLink link;
        private bool busy;
        private volatile bool stop;
        private int rxCount, rxBad;
        private DateTime lastStatus, nextRequest;

        public BoardPanel(string name, string portName, int index)
        {
            Text = name;
            Dock = DockStyle.Fill;
            Padding = new Padding(8);

            baud.Items.AddRange(new object[] { "115200", "230400", "460800", "921600" });
            baud.Text = "115200";
            string[] found = BoardLink.PortNames();
            port.Items.AddRange(found);
            port.Text = portName ?? (index < found.Length ? found[index] : "");

            var grid = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 1, RowCount = 5 };
            grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100));
            grid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            grid.RowStyles.Add(new RowStyle(SizeType.Absolute, 44));
            grid.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
            grid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            grid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            grid.Controls.Add(MakeRow(port, baud, connect), 0, 0);
            grid.Controls.Add(status, 0, 1);
            grid.Controls.Add(log, 0, 2);
            grid.Controls.Add(MakeRow(entry, send), 0, 3);
            var row = new FlowLayoutPanel { AutoSize = true, Dock = DockStyle.Fill, Margin = Padding.Empty, WrapContents = false };
            row.Controls.AddRange(new Control[] { MakeLabel("횟수"), count, MakeLabel("바이트"), size, test, save });
            grid.Controls.Add(row, 0, 4);
            Controls.Add(grid);

            port.DropDown += (s, e) =>
            {
                port.Items.Clear();
                port.Items.AddRange(BoardLink.PortNames());
            };
            connect.Click += (s, e) => { if (link == null) Connect(); else Disconnect("연결을 끊었습니다.", Info); };
            send.Click += (s, e) => SendText();
            entry.KeyDown += (s, e) =>
            {
                if (e.KeyCode != Keys.Enter) return;
                e.SuppressKeyPress = true;                           // 경고음 방지
                SendText();
            };
            test.Click += (s, e) => { if (busy) stop = true; else RunTest(); };
            save.Click += (s, e) => SaveLog();
            timer.Tick += (s, e) => OnTick();
            timer.Start();
        }

        private static Button MakeButton(string text)
        {
            return new Button { Text = text, AutoSize = true, MinimumSize = new Size(88, 27) };
        }

        private static Label MakeLabel(string text)
        {
            return new Label { Text = text, AutoSize = true, Anchor = AnchorStyles.Left };
        }

        /// <summary>첫 부품이 남는 폭을 차지하는 한 줄</summary>
        private static TableLayoutPanel MakeRow(params Control[] items)
        {
            var t = new TableLayoutPanel { AutoSize = true, Dock = DockStyle.Fill, Margin = Padding.Empty, ColumnCount = items.Length, RowCount = 1 };
            for (int i = 0; i < items.Length; i++)
            {
                t.ColumnStyles.Add(i == 0 ? new ColumnStyle(SizeType.Percent, 100) : new ColumnStyle(SizeType.AutoSize));
                if (items[i].Dock == DockStyle.Fill) { items[i].Dock = DockStyle.None; items[i].Anchor = AnchorStyles.Left | AnchorStyles.Right; }
                t.Controls.Add(items[i], i, 0);
            }
            return t;
        }

        public void Connect()
        {
            string name = port.Text.Trim();
            int rate;
            if (name.Length == 0) { Write("COM 포트를 고르세요.", Bad); return; }
            if (!int.TryParse(baud.Text, out rate) || rate <= 0) { Write("통신 속도는 숫자로 넣으세요.", Bad); return; }

            BoardLink l;
            try { l = new BoardLink(name, rate); }
            catch (Exception e) when (BoardLink.IsPortError(e))
            {
                Write("포트를 열 수 없음: " + e.Message, Bad);
                return;
            }
            // link == l 검사: 끊고 다시 연결했을 때 이전 연결이 남긴 이벤트를 버린다
            Action<Action> post = a => inbox.Enqueue(() => { if (link == l) a(); });
            l.TextReceived += t => post(() => Write("받음 ← " + t, Received));
            l.TestReceived += ok => post(() => OnTestData(ok));
            l.StatusReceived += s => post(() => OnStatus(s));
            l.Lost += why => post(() => Disconnect("포트 연결이 끊김: " + why, Bad));
            link = l;
            l.Start();
            rxCount = rxBad = 0;
            lastStatus = DateTime.UtcNow;
            nextRequest = DateTime.MinValue;
            connect.Text = "끊기";
            port.Enabled = baud.Enabled = false;
            ShowStatus("보드 상태를 기다리는 중", Info);
            Write(name + " 연결", Info);
        }

        private void Disconnect(string why, Color color)
        {
            Shutdown();
            connect.Text = "연결";
            port.Enabled = baud.Enabled = true;
            ShowStatus("연결 안 됨", Info);
            Write(why, color);
        }

        /// <summary>전송을 멈추고 포트를 닫는다.</summary>
        public void Shutdown()
        {
            stop = true;
            BoardLink l = link;
            link = null;
            if (l != null) l.Dispose();
        }

        private void OnTick()
        {
            Action a;
            while (inbox.TryDequeue(out a)) a();
            if (link == null) return;

            DateTime now = DateTime.UtcNow;
            if (now >= nextRequest)
            {
                nextRequest = now.AddSeconds(1);
                BoardLink l = link;
                // 포트가 막혀도 화면이 멈추지 않게 다른 스레드에서 쓴다. 끊김은 Lost 이벤트로 알린다.
                ThreadPool.QueueUserWorkItem(_ => { try { l.RequestStatus(); } catch (LinkException) { } });
            }
            if ((now - lastStatus).TotalSeconds > 3)
                ShowStatus("보드 응답 없음: 전원, 포트, 통신 속도를 확인하세요.", Bad);
        }

        private void OnStatus(BoardStatus s)
        {
            lastStatus = DateTime.UtcNow;
            ShowStatus(s.ToString(), s.Ok ? Received : Bad);
        }

        private void OnTestData(bool ok)
        {
            rxCount++;
            if (!ok) { rxBad++; Write("시험 데이터 내용 불일치", Bad); }
            else if (rxCount % 100 == 0) Write(string.Format("시험 데이터 누적 수신 {0}, 불일치 {1}", rxCount, rxBad), Received);
        }

        /// <summary>오래 걸리는 전송을 다른 스레드에서 실행한다. 한 번에 하나만 돈다.</summary>
        private void RunJob(Action<BoardLink> work)
        {
            if (link == null) { Write("먼저 포트를 연결하세요.", Bad); return; }
            if (busy) { Write("앞의 전송이 끝난 뒤 다시 누르세요.", Bad); return; }
            busy = true;
            stop = false;
            BoardLink l = link;
            new Thread(() =>
            {
                try { work(l); }
                catch (LinkException e) { inbox.Enqueue(() => Write("전송 실패: " + e.Message, Bad)); }
                finally { inbox.Enqueue(() => { busy = false; test.Text = "반복 시험"; }); }
            }) { IsBackground = true }.Start();
        }

        private void SendText()
        {
            string text = entry.Text;
            if (text.Length == 0) return;
            RunJob(l =>
            {
                double ms = l.SendText(text);
                inbox.Enqueue(() =>
                {
                    Write(string.Format("보냄 → {0}   (상대 수신 확인 {1:F0} ms)", text, ms), Sent);
                    if (entry.Text == text) entry.Clear();
                });
            });
        }

        private void RunTest()
        {
            int n = (int)count.Value, bytes = (int)size.Value;
            RunJob(l =>
            {
                TestResult r = l.RunTest(n, bytes, done => inbox.Enqueue(() => test.Text = "중지 " + done + "/" + n), () => stop);
                inbox.Enqueue(() => Write("반복 시험 결과: " + r, r.Passed ? Sent : Bad));
            });
        }

        private void ShowStatus(string text, Color color)
        {
            status.Text = text;
            status.ForeColor = color;
        }

        private void Write(string text, Color color)
        {
            if (log.Lines.Length > MaxLogLines)
            {
                log.Select(0, log.GetFirstCharIndexFromLine(MaxLogLines / 5));
                log.ReadOnly = false;
                log.SelectedText = "";
                log.ReadOnly = true;
            }
            log.Select(log.TextLength, 0);
            log.SelectionColor = color;
            log.AppendText(DateTime.Now.ToString("HH:mm:ss") + "  " + text + "\n");
            log.ScrollToCaret();
        }

        private void SaveLog()
        {
            using (var d = new SaveFileDialog { Filter = "텍스트 (*.txt)|*.txt", DefaultExt = "txt",
                                                FileName = "LAN8770_" + DateTime.Now.ToString("yyyyMMdd_HHmmss") + ".txt" })
            {
                if (d.ShowDialog(this) != DialogResult.OK) return;
                try { File.WriteAllText(d.FileName, log.Text.Replace("\r\n", "\n").Replace("\n", "\r\n"), new UTF8Encoding(true)); }
                catch (Exception e) when (e is IOException || e is UnauthorizedAccessException)
                {
                    Write("기록을 저장할 수 없음: " + e.Message, Bad);
                }
            }
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing) { timer.Dispose(); Shutdown(); }
            base.Dispose(disposing);
        }
    }
}
