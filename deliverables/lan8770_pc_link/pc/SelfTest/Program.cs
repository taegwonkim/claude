using System;
using System.Collections.Concurrent;
using System.Linq;
using System.Threading;

namespace Lan8770Link
{
    /// <summary>보드 두 대를 한 PC에 연결하고 양방향을 자동으로 시험한다. 종료 코드: 0 합격, 1 불합격, 2 사용법 오류</summary>
    internal static class Program
    {
        private sealed class Side
        {
            public string Name;
            public BoardLink Link;
            public volatile BoardStatus Status;
            public readonly ConcurrentQueue<string> Texts = new ConcurrentQueue<string>();
            public readonly ConcurrentQueue<bool> Tests = new ConcurrentQueue<bool>();
        }

        private static int Main(string[] args)
        {
            int count = 100, size = 256, baud = 115200;
            string[] ports = args.TakeWhile(x => !x.StartsWith("--")).ToArray();
            string[] opts = args.Skip(ports.Length).ToArray();
            bool ok = ports.Length == 2 && opts.Length % 2 == 0;
            for (int i = 0; ok && i < opts.Length; i += 2)
            {
                int v;
                ok = int.TryParse(opts[i + 1], out v) && v > 0;
                if (opts[i] == "--count") count = v;
                else if (opts[i] == "--size") size = v;
                else if (opts[i] == "--baud") baud = v;
                else ok = false;
            }
            if (!ok || size < 4 || size > Protocol.MaxPayload)
            {
                Console.WriteLine("사용법: LAN8770SelfTest.exe COM5 COM6 [--count 100] [--size 256] [--baud 115200]");
                Console.WriteLine("  --count  방향마다 보낼 횟수 (1 이상)");
                Console.WriteLine("  --size   한 번에 보낼 바이트 (4~" + Protocol.MaxPayload + ")");
                return 2;
            }

            var a = new Side { Name = "A" };
            var b = new Side { Name = "B" };
            try
            {
                Open(a, ports[0], baud);
                Open(b, ports[1], baud);
                WaitForLink(a, b);
                foreach (var s in new[] { a, b })
                    Console.WriteLine("[보드 " + s.Name + "] " + (s.Status != null ? s.Status.ToString() : "상태 응답 없음 (포트, 속도, 전원 확인)"));
                bool pass = TestDirection(a, b, count, size) & TestDirection(b, a, count, size);
                Console.WriteLine("전체 결과: " + (pass ? "합격" : "불합격"));
                return pass ? 0 : 1;
            }
            catch (Exception e) when (BoardLink.IsPortError(e))
            {
                Console.WriteLine("포트를 열 수 없음: " + e.Message);
                return 1;
            }
            finally
            {
                if (a.Link != null) a.Link.Dispose();
                if (b.Link != null) b.Link.Dispose();
            }
        }

        private static void Open(Side s, string port, int baud)
        {
            s.Link = new BoardLink(port, baud);
            s.Link.TextReceived += s.Texts.Enqueue;
            s.Link.TestReceived += s.Tests.Enqueue;
            s.Link.StatusReceived += st => s.Status = st;
            s.Link.Lost += why => Console.WriteLine("[보드 " + s.Name + "] 포트 연결이 끊김: " + why);
            s.Link.Start();
        }

        /// <summary>두 보드의 T1 링크가 연결될 때까지 최대 5초 기다린다.</summary>
        private static void WaitForLink(Side a, Side b)
        {
            DateTime end = DateTime.UtcNow.AddSeconds(5);
            while (DateTime.UtcNow < end && !(a.Status != null && a.Status.Ok && b.Status != null && b.Status.Ok))
            {
                foreach (var s in new[] { a, b })
                    try { s.Link.RequestStatus(); } catch (LinkException) { }
                Thread.Sleep(200);
            }
        }

        private static bool TestDirection(Side tx, Side rx, int count, int size)
        {
            string head = "[" + tx.Name + " -> " + rx.Name + "] ";
            string msg = "안녕하세요, " + tx.Name + "에서 " + rx.Name + "로 보냅니다.";
            try
            {
                tx.Link.SendText(msg);
                TestResult r = tx.Link.RunTest(count, size, n => { }, () => false);
                Thread.Sleep(100);
                int got = rx.Tests.Count, bad = rx.Tests.Count(v => !v);
                bool pass = r.Passed && got == count && bad == 0 && rx.Texts.Contains(msg);
                Console.WriteLine(head + (pass ? "합격" : "불합격") + ": " + r + ", 상대 수신 " + got + ", 내용 불일치 " + bad);
                return pass;
            }
            catch (LinkException e)
            {
                Console.WriteLine(head + "불합격: " + e.Message);
                return false;
            }
        }
    }
}
