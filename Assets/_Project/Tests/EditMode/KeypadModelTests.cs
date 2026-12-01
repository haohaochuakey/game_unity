using NUnit.Framework;
using TheLastRoom.Core;

namespace TheLastRoom.Tests
{
    public class KeypadModelTests
    {
        [Test]
        public void StartsEmpty()
        {
            var keypad = new KeypadModel(4);

            Assert.IsTrue(keypad.IsEmpty);
            Assert.IsFalse(keypad.IsFull);
            Assert.AreEqual(string.Empty, keypad.Value);
        }

        [Test]
        public void AppendDigit_FillsBuffer()
        {
            var keypad = new KeypadModel(4);

            Assert.IsTrue(keypad.Append('4'));
            Assert.IsTrue(keypad.Append(7));
            Assert.AreEqual("47", keypad.Value);
            Assert.AreEqual(2, keypad.Value.Length);
        }

        [Test]
        public void Append_StopsAtMaxDigits()
        {
            var keypad = new KeypadModel(4);
            keypad.Append('1');
            keypad.Append('2');
            keypad.Append('3');
            keypad.Append('4');

            Assert.IsTrue(keypad.IsFull);
            Assert.IsFalse(keypad.Append('5'));
            Assert.AreEqual("1234", keypad.Value);
        }

        [Test]
        public void Append_RejectsNonDigitsAndOutOfRangeInts()
        {
            var keypad = new KeypadModel(4);

            Assert.IsFalse(keypad.Append('a'));
            Assert.IsFalse(keypad.Append(' '));
            Assert.IsFalse(keypad.Append(-1));
            Assert.IsFalse(keypad.Append(10));
            Assert.IsTrue(keypad.IsEmpty);
        }

        [Test]
        public void Delete_RemovesLastDigitOnly()
        {
            var keypad = new KeypadModel(4);
            keypad.Append('4');
            keypad.Append('7');
            keypad.Append('1');

            Assert.IsTrue(keypad.Delete());
            Assert.AreEqual("47", keypad.Value);
            Assert.IsFalse(new KeypadModel(4).Delete());
        }

        [Test]
        public void Clear_EmptiesBuffer()
        {
            var keypad = new KeypadModel(4);
            keypad.Append('4');
            keypad.Append('7');

            keypad.Clear();

            Assert.IsTrue(keypad.IsEmpty);
            Assert.AreEqual(string.Empty, keypad.Value);
        }

        [Test]
        public void Constructor_RejectsZeroDigits()
        {
            Assert.Throws<System.ArgumentOutOfRangeException>(() => new KeypadModel(0));
        }
    }

    public class GameRulesTests
    {
        [Test]
        public void FormatTime_UsesMinutesAndSeconds()
        {
            Assert.AreEqual("00:00", GameRules.FormatTime(0f));
            Assert.AreEqual("00:07", GameRules.FormatTime(7.9f));
            Assert.AreEqual("01:01", GameRules.FormatTime(61f));
            Assert.AreEqual("10:05", GameRules.FormatTime(605.4f));
        }

        [Test]
        public void FormatTime_ClampsNegativeValues()
        {
            Assert.AreEqual("00:00", GameRules.FormatTime(-12f));
        }
    }
}
