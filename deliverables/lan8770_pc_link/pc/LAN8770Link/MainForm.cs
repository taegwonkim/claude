using System.Drawing;
using System.Windows.Forms;

namespace Lan8770Link
{
    /// <summary>보드 A와 B를 좌우에 놓은 주 화면</summary>
    internal sealed class MainForm : Form
    {
        public readonly BoardPanel[] Boards = new BoardPanel[2];

        public MainForm(string[] ports)
        {
            SuspendLayout();
            AutoScaleDimensions = new SizeF(96, 96);
            AutoScaleMode = AutoScaleMode.Dpi;
            Font = new Font("맑은 고딕", 9f);
            Text = "LAN8770 링크 시험";
            ClientSize = new Size(1160, 640);
            MinimumSize = new Size(940, 480);
            StartPosition = FormStartPosition.CenterScreen;

            var grid = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 2, RowCount = 2, Padding = new Padding(6) };
            grid.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
            grid.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            for (int i = 0; i < 2; i++)
            {
                grid.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 50));
                Boards[i] = new BoardPanel("보드 " + "AB"[i], i < ports.Length ? ports[i] : null, i);
                grid.Controls.Add(Boards[i], i, 0);
            }
            var hint = new Label
            {
                Text = "PC 한 대에 두 보드를 모두 연결하면 양쪽을 쓰고, PC가 두 대면 각 PC에서 한쪽만 연결하세요.",
                AutoSize = true, Anchor = AnchorStyles.None, Margin = new Padding(6)
            };
            grid.Controls.Add(hint, 0, 1);
            grid.SetColumnSpan(hint, 2);
            Controls.Add(grid);
            ResumeLayout(true);

            Shown += (s, e) =>
            {
                for (int i = 0; i < 2 && i < ports.Length; i++) Boards[i].Connect();
            };
            FormClosing += (s, e) => { foreach (var b in Boards) b.Shutdown(); };
        }
    }
}
