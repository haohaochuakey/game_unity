using System.Text;

namespace TheLastRoom.Core
{
    /// <summary>Digit buffer behind the door keypad. No Unity dependencies.</summary>
    public sealed class KeypadModel
    {
        private readonly StringBuilder buffer = new StringBuilder();

        public KeypadModel(int maxDigits)
        {
            if (maxDigits < 1)
            {
                throw new System.ArgumentOutOfRangeException(nameof(maxDigits));
            }

            MaxDigits = maxDigits;
        }

        public int MaxDigits { get; }
        public string Value => buffer.ToString();
        public bool IsFull => buffer.Length >= MaxDigits;
        public bool IsEmpty => buffer.Length == 0;

        public bool Append(char digit)
        {
            if (!char.IsDigit(digit) || IsFull)
            {
                return false;
            }

            buffer.Append(digit);
            return true;
        }

        public bool Append(int digit)
        {
            return digit >= 0 && digit <= 9 && Append((char)('0' + digit));
        }

        public bool Delete()
        {
            if (IsEmpty)
            {
                return false;
            }

            buffer.Length--;
            return true;
        }

        public void Clear()
        {
            buffer.Length = 0;
        }

        public override string ToString()
        {
            return buffer.ToString();
        }
    }
}
