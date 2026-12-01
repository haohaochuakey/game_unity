using System;

namespace TheLastRoom.Core
{
    public enum SessionState
    {
        Playing,
        Escaped,
        LockedDown
    }

    public enum CodeResult
    {
        /// <summary>The code was correct; the door is unlocked.</summary>
        Accepted,
        /// <summary>The code was wrong; one attempt is consumed.</summary>
        Wrong,
        /// <summary>The input length does not match; no attempt is consumed.</summary>
        Incomplete,
        /// <summary>The run has ended (lockdown) or the attempts are exhausted.</summary>
        LockedOut
    }

    /// <summary>
    /// Deterministic escape-room state: attempts, door access, outcome and time.
    /// Rendering and input never live here so the rules are unit-testable.
    /// </summary>
    public sealed class GameSession
    {
        private readonly string code;

        public GameSession(string code, int maxAttempts = GameRules.MaxAttempts)
        {
            if (string.IsNullOrEmpty(code))
            {
                throw new ArgumentException("The door code must not be empty.", nameof(code));
            }

            if (maxAttempts < 1)
            {
                throw new ArgumentOutOfRangeException(nameof(maxAttempts), "At least one attempt is required.");
            }

            this.code = code;
            MaxAttempts = maxAttempts;
            AttemptsRemaining = maxAttempts;
            State = SessionState.Playing;
        }

        public string Code => code;
        public int CodeLength => code.Length;
        public int MaxAttempts { get; }
        public int AttemptsRemaining { get; private set; }
        public int AttemptsUsed => MaxAttempts - AttemptsRemaining;
        public SessionState State { get; private set; }
        public bool DoorUnlocked { get; private set; }
        public float ElapsedSeconds { get; private set; }
        public bool IsPlaying => State == SessionState.Playing;

        /// <summary>
        /// Submits a code. Wrong codes consume an attempt; the last one locks the
        /// room down. Once the door is unlocked, further entries are ignored.
        /// </summary>
        public CodeResult SubmitCode(string input)
        {
            if (State != SessionState.Playing)
            {
                return CodeResult.LockedOut;
            }

            if (DoorUnlocked)
            {
                return CodeResult.Accepted;
            }

            if (string.IsNullOrEmpty(input) || input.Length != code.Length)
            {
                return CodeResult.Incomplete;
            }

            if (string.Equals(input, code, StringComparison.Ordinal))
            {
                DoorUnlocked = true;
                return CodeResult.Accepted;
            }

            AttemptsRemaining--;
            if (AttemptsRemaining <= 0)
            {
                AttemptsRemaining = 0;
                State = SessionState.LockedDown;
                return CodeResult.LockedOut;
            }

            return CodeResult.Wrong;
        }

        /// <summary>Ends the run as escaped, only when the door was unlocked.</summary>
        public bool MarkEscaped()
        {
            if (State != SessionState.Playing || !DoorUnlocked)
            {
                return false;
            }

            State = SessionState.Escaped;
            return true;
        }

        /// <summary>Advances the clock while the player is still in the room.</summary>
        public void Tick(float deltaSeconds)
        {
            if (State == SessionState.Playing && deltaSeconds > 0f)
            {
                ElapsedSeconds += deltaSeconds;
            }
        }
    }
}
