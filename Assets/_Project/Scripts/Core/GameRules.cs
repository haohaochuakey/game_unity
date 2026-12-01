using System;
using System.Globalization;

namespace TheLastRoom.Core
{
    /// <summary>Authored rules for the starting room. No Unity dependencies.</summary>
    public static class GameRules
    {
        public const string DoorCode = "4712";
        public const int CodeLength = 4;
        public const int MaxAttempts = 3;

        /// <summary>Formats elapsed seconds as mm:ss, clamped at zero.</summary>
        public static string FormatTime(float seconds)
        {
            int total = (int)Math.Floor(Math.Max(0f, seconds));
            return string.Format(CultureInfo.InvariantCulture, "{0:00}:{1:00}", total / 60, total % 60);
        }
    }
}
