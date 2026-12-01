using NUnit.Framework;
using TheLastRoom.Core;

namespace TheLastRoom.Tests
{
    public class GameSessionTests
    {
        private static GameSession NewSession()
        {
            return new GameSession(GameRules.DoorCode, GameRules.MaxAttempts);
        }

        [Test]
        public void NewSession_StartsPlayingWithFullAttempts()
        {
            var session = NewSession();

            Assert.AreEqual(SessionState.Playing, session.State);
            Assert.AreEqual(3, session.AttemptsRemaining);
            Assert.AreEqual(0, session.AttemptsUsed);
            Assert.IsFalse(session.DoorUnlocked);
            Assert.AreEqual(0f, session.ElapsedSeconds);
        }

        [Test]
        public void CorrectCode_UnlocksDoorWithoutEndingRun()
        {
            var session = NewSession();

            var result = session.SubmitCode("4712");

            Assert.AreEqual(CodeResult.Accepted, result);
            Assert.IsTrue(session.DoorUnlocked);
            Assert.AreEqual(SessionState.Playing, session.State);
            Assert.AreEqual(3, session.AttemptsRemaining);
        }

        [Test]
        public void WrongCode_ConsumesAttemptAndKeepsPlaying()
        {
            var session = NewSession();

            var result = session.SubmitCode("1111");

            Assert.AreEqual(CodeResult.Wrong, result);
            Assert.AreEqual(2, session.AttemptsRemaining);
            Assert.AreEqual(1, session.AttemptsUsed);
            Assert.AreEqual(SessionState.Playing, session.State);
            Assert.IsFalse(session.DoorUnlocked);
        }

        [Test]
        public void ThirdWrongCode_LocksRoomDown()
        {
            var session = NewSession();
            session.SubmitCode("0000");
            session.SubmitCode("1111");

            var result = session.SubmitCode("2222");

            Assert.AreEqual(CodeResult.LockedOut, result);
            Assert.AreEqual(0, session.AttemptsRemaining);
            Assert.AreEqual(3, session.AttemptsUsed);
            Assert.AreEqual(SessionState.LockedDown, session.State);
            Assert.IsFalse(session.DoorUnlocked);
        }

        [Test]
        public void CorrectCodeAfterLockdown_IsRejected()
        {
            var session = NewSession();
            session.SubmitCode("0000");
            session.SubmitCode("1111");
            session.SubmitCode("2222");

            var result = session.SubmitCode("4712");

            Assert.AreEqual(CodeResult.LockedOut, result);
            Assert.IsFalse(session.DoorUnlocked);
            Assert.AreEqual(SessionState.LockedDown, session.State);
        }

        [Test]
        public void IncompleteCode_DoesNotConsumeAttempt()
        {
            var session = NewSession();

            Assert.AreEqual(CodeResult.Incomplete, session.SubmitCode("47"));
            Assert.AreEqual(CodeResult.Incomplete, session.SubmitCode(""));
            Assert.AreEqual(CodeResult.Incomplete, session.SubmitCode(null));
            Assert.AreEqual(3, session.AttemptsRemaining);
            Assert.AreEqual(SessionState.Playing, session.State);
        }

        [Test]
        public void CodeAfterUnlock_DoesNotConsumeAttempts()
        {
            var session = NewSession();
            session.SubmitCode("4712");

            var result = session.SubmitCode("9999");

            Assert.AreEqual(CodeResult.Accepted, result);
            Assert.AreEqual(3, session.AttemptsRemaining);
            Assert.AreEqual(SessionState.Playing, session.State);
        }

        [Test]
        public void MarkEscaped_RequiresUnlockedDoor()
        {
            var session = NewSession();

            Assert.IsFalse(session.MarkEscaped());
            Assert.AreEqual(SessionState.Playing, session.State);

            session.SubmitCode("4712");

            Assert.IsTrue(session.MarkEscaped());
            Assert.AreEqual(SessionState.Escaped, session.State);
            Assert.IsFalse(session.IsPlaying);
        }

        [Test]
        public void MarkEscaped_CannotHappenTwice()
        {
            var session = NewSession();
            session.SubmitCode("4712");
            session.MarkEscaped();

            Assert.IsFalse(session.MarkEscaped());
        }

        [Test]
        public void Tick_OnlyCountsWhilePlaying()
        {
            var session = NewSession();

            session.Tick(1.5f);
            session.Tick(2.5f);
            Assert.AreEqual(4f, session.ElapsedSeconds, 1e-4f);

            session.SubmitCode("4712");
            session.MarkEscaped();
            session.Tick(5f);

            Assert.AreEqual(4f, session.ElapsedSeconds, 1e-4f);
        }

        [Test]
        public void Tick_IgnoresNegativeDelta()
        {
            var session = NewSession();

            session.Tick(-3f);

            Assert.AreEqual(0f, session.ElapsedSeconds);
        }

        [Test]
        public void Constructor_RejectsMissingCodeAndZeroAttempts()
        {
            Assert.Throws<System.ArgumentException>(() => new GameSession(""));
            Assert.Throws<System.ArgumentOutOfRangeException>(() => new GameSession("4712", 0));
        }
    }
}
