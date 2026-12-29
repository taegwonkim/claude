using System;
using System.Collections.Generic;

namespace Lan8770Link
{
    /// <summary>프레임 종류. 펌웨어 bridge.c와 같은 값이다.</summary>
    internal enum FrameType : byte
    {
        Text = 0x01, Ack = 0x02, Test = 0x03,
        StatusRequest = 0x10, Status = 0x11, Nak = 0x12
    }

    internal sealed class Frame
    {
        public FrameType Type;
        public ushort Seq;
        public byte[] Payload;
    }

    /// <summary>시리얼 프레임: A5 5A | 종류 1 | 순번 2 | 길이 2 | 데이터 | CRC-16 2 (리틀 엔디언)</summary>
    internal static class Protocol
    {
        public const byte Sof0 = 0xA5, Sof1 = 0x5A;
        public const int MaxPayload = 1024;
        public const int Overhead = 9;

        /// <summary>CRC-16/CCITT-FALSE (다항식 0x1021, 초기값 0xFFFF)</summary>
        public static ushort Crc16(byte[] data, int offset, int count)
        {
            int c = 0xFFFF;
            for (int i = offset; i < offset + count; i++)
            {
                c ^= data[i] << 8;
                for (int b = 0; b < 8; b++)
                    c = ((c & 0x8000) != 0 ? (c << 1) ^ 0x1021 : c << 1) & 0xFFFF;
            }
            return (ushort)c;
        }

        public static byte[] Encode(FrameType type, ushort seq, byte[] payload)
        {
            int n = payload.Length;
            var f = new byte[Overhead + n];
            f[0] = Sof0;
            f[1] = Sof1;
            f[2] = (byte)type;
            f[3] = (byte)seq;
            f[4] = (byte)(seq >> 8);
            f[5] = (byte)n;
            f[6] = (byte)(n >> 8);
            Buffer.BlockCopy(payload, 0, f, 7, n);
            ushort crc = Crc16(f, 2, 5 + n);
            f[7 + n] = (byte)crc;
            f[8 + n] = (byte)(crc >> 8);
            return f;
        }

        /// <summary>시험 데이터: 번호 4바이트 뒤에 번호부터 1씩 커지는 값</summary>
        public static byte[] MakeTestPayload(uint index, int size)
        {
            var p = new byte[size];
            for (int i = 0; i < 4; i++) p[i] = (byte)(index >> (8 * i));
            for (int i = 4; i < size; i++) p[i] = (byte)(index + (uint)(i - 4));
            return p;
        }

        public static bool IsTestPayloadValid(byte[] p)
        {
            if (p.Length < 4) return false;
            uint index = BitConverter.ToUInt32(p, 0);
            for (int i = 4; i < p.Length; i++)
                if (p[i] != (byte)(index + (uint)(i - 4))) return false;
            return true;
        }
    }

    /// <summary>바이트 흐름에서 프레임을 꺼낸다. CRC가 틀리면 1바이트 뒤부터 다시 찾는다.</summary>
    internal sealed class FrameParser
    {
        private byte[] buf = new byte[8192];
        private int len;

        public List<Frame> Feed(byte[] data, int count)
        {
            if (len + count > buf.Length) Array.Resize(ref buf, len + count);
            Buffer.BlockCopy(data, 0, buf, len, count);
            len += count;

            var frames = new List<Frame>();
            int pos = 0;
            while (len - pos >= 2)
            {
                if (buf[pos] != Protocol.Sof0 || buf[pos + 1] != Protocol.Sof1) { pos++; continue; }
                if (len - pos < 7) break;
                int n = buf[pos + 5] | buf[pos + 6] << 8;
                if (n > Protocol.MaxPayload) { pos++; continue; }
                if (len - pos < Protocol.Overhead + n) break;
                int crc = buf[pos + 7 + n] | buf[pos + 8 + n] << 8;
                if (Protocol.Crc16(buf, pos + 2, 5 + n) != crc) { pos++; continue; }

                var f = new Frame
                {
                    Type = (FrameType)buf[pos + 2],
                    Seq = (ushort)(buf[pos + 3] | buf[pos + 4] << 8),
                    Payload = new byte[n]
                };
                Buffer.BlockCopy(buf, pos + 7, f.Payload, 0, n);
                frames.Add(f);
                pos += Protocol.Overhead + n;
            }
            len -= pos;
            Buffer.BlockCopy(buf, pos, buf, 0, len);
            return frames;
        }
    }

    /// <summary>보드가 보내는 상태 (40바이트)</summary>
    internal sealed class BoardStatus
    {
        public const int Size = 40;
        public bool Link;
        public byte PhyAddress, Error;
        public uint PhyId, UartErrors, EthTx, EthRx, EthErrors, Dropped, MacCrcErrors;

        public static BoardStatus Parse(byte[] p)
        {
            if (p.Length != Size) return null;
            // 0 버전, 1 링크, 2 PHY 주소, 3 오류, 이후 32비트 9개: PHY ID, 가동 시간, 시리얼 수신, ...
            Func<int, uint> u32 = i => BitConverter.ToUInt32(p, 4 + 4 * i);
            return new BoardStatus
            {
                Link = p[1] != 0, PhyAddress = p[2], Error = p[3],
                PhyId = u32(0), UartErrors = u32(3), EthTx = u32(4), EthRx = u32(5),
                EthErrors = u32(6), Dropped = u32(7), MacCrcErrors = u32(8)
            };
        }

        public bool Ok { get { return Link && Error == 0; } }

        public override string ToString()
        {
            switch (Error)
            {
                case 0: break;
                case 1: return "PHY 응답 없음 (MDIO, 리셋, 3.3 V 확인)";
                case 2: return "ETH 초기화 실패 (PA1의 50 MHz REF_CLK 확인)";
                case 3: return "펌웨어 초기화 오류";
                default: return "오류 " + Error;
            }
            return string.Format("T1 링크 {0}  |  PHY {1}번, ID {2:X8}", Link ? "연결" : "끊김", PhyAddress, PhyId)
                + Environment.NewLine
                + string.Format("T1 송신 {0} / 수신 {1} / 오류 {2}  |  MAC CRC 오류 {3}  |  시리얼 오류 {4}  |  버림 {5}",
                    EthTx, EthRx, EthErrors, MacCrcErrors, UartErrors, Dropped);
        }
    }
}
