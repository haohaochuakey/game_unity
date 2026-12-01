using System;

namespace TheLastRoom.Core
{
    /// <summary>Where the player is in the escape, used to pick the right hint ladder.</summary>
    public enum HintStage
    {
        FindMemo,
        EnterCode,
        LeaveRoom
    }

    /// <summary>
    /// Three hints per stage, from a nudge to the direct answer. No Unity dependencies.
    /// </summary>
    public static class HintBook
    {
        public const int MaxLevel = 3;

        public static string Title(HintStage stage)
        {
            switch (stage)
            {
                case HintStage.FindMemo:
                    return "BƯỚC 1  ·  TÌM MANH MỐI";
                case HintStage.EnterCode:
                    return "BƯỚC 2  ·  MỞ CỬA PHÍA BẮC";
                default:
                    return "BƯỚC 3  ·  RA KHỎI PHÒNG";
            }
        }

        public static string Text(HintStage stage, int level)
        {
            int step = Math.Max(1, Math.Min(MaxLevel, level));

            switch (stage)
            {
                case HintStage.FindMemo:
                    return step == 1
                        ? "Phòng trực nào cũng để lại giấy tờ. Nhìn quanh chỗ bàn làm việc ở góc tây."
                        : step == 2
                            ? "Trên mặt bàn có một tờ biên bản đã ố vàng. Đi tới sát bàn và nhìn xuống."
                            : "Ngắm vào tờ giấy trên bàn rồi nhấn E để đọc. Mã cửa nằm trong đó.";

                case HintStage.EnterCode:
                    return step == 1
                        ? "Cửa thoát hiểm khoá bằng bàn phím số gắn trên tường phía bắc."
                        : step == 2
                            ? "Bàn phím nằm bên trái khung cửa. Mã gồm bốn chữ số, đúng như biên bản ghi."
                            : "Nhập 4 7 1 2 rồi nhấn Enter. Sai ba lần, căn phòng sẽ bị phong toả.";

                default:
                    return step == 1
                        ? "Cửa đã mở. Hành lang thoát hiểm nằm ngay sau khung cửa."
                        : step == 2
                            ? "Bước qua cửa phía bắc và đi thẳng tới cuối hành lang."
                            : "Đi vào vùng sáng có chữ \"LỐI RA\" ở cuối hành lang để kết thúc.";
            }
        }
    }
}
