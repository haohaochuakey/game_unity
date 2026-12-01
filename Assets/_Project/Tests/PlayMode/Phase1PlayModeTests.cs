using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using TheLastRoom.Core;
using TheLastRoom.World;

namespace TheLastRoom.Tests
{
    public sealed class Phase1PlayModeTests
    {
        private GameManager game;

        [UnitySetUp]
        public IEnumerator SetUp()
        {
            game = new GameObject("THE LAST ROOM (test)").AddComponent<GameManager>();
            yield return null;
        }

        [UnityTearDown]
        public IEnumerator TearDown()
        {
            foreach (var manager in Object.FindObjectsByType<GameManager>(FindObjectsSortMode.None))
            {
                Object.Destroy(manager.gameObject);
            }

            yield return null;
        }

        [UnityTest]
        public IEnumerator Boot_BuildsRoomPlayerAndUi()
        {
            Assert.IsNotNull(game.Session);
            Assert.IsNotNull(game.Ui);
            Assert.IsNotNull(game.PlayerCamera);
            Assert.IsNotNull(GameObject.Find("Player"));
            Assert.IsNotNull(GameObject.Find("Player").GetComponent<TheLastRoom.Player.PlayerController>());
            Assert.IsTrue(game.Ui.Hud.gameObject.activeInHierarchy);
            yield return null;
        }

        [UnityTest]
        public IEnumerator CorrectCode_OpensDoor_AndExitEscapes()
        {
            game.OpenKeypad();
            Assert.IsTrue(game.Ui.Keypad.IsVisible);

            foreach (char digit in GameRules.DoorCode)
            {
                game.PressDigit(digit - '0');
            }

            game.SubmitCode();

            Assert.IsTrue(game.Session.DoorUnlocked);
            Assert.AreEqual(SessionState.Playing, game.Session.State);

            yield return new WaitForSeconds(0.3f);
            Assert.IsFalse(game.Ui.Keypad.IsVisible);

            yield return new WaitForSeconds(1.4f);
            Assert.IsTrue(game.IsDoorOpen);

            game.HandleExitReached();
            yield return null;

            Assert.AreEqual(SessionState.Escaped, game.Session.State);
            Assert.IsTrue(game.Ui.End.IsVisible);
        }

        [UnityTest]
        public IEnumerator ThreeWrongCodes_TriggerLockdownAndLoseScreen()
        {
            game.OpenKeypad();

            for (int attempt = 0; attempt < 3; attempt++)
            {
                game.PressDigit(0);
                game.PressDigit(0);
                game.PressDigit(0);
                game.PressDigit(0);
                game.SubmitCode();
                yield return null;
            }

            Assert.AreEqual(SessionState.LockedDown, game.Session.State);
            Assert.AreEqual(0, game.Session.AttemptsRemaining);

            yield return new WaitForSeconds(0.3f);
            Assert.IsTrue(game.Ui.Keypad.IsVisible == false);

            yield return new WaitForSecondsRealtime(3.4f);

            Assert.IsTrue(game.Ui.End.IsVisible);
        }

        [UnityTest]
        public IEnumerator RestartGame_RebuildsFreshSession()
        {
            game.OpenKeypad();
            for (int attempt = 0; attempt < 3; attempt++)
            {
                game.PressDigit(1);
                game.PressDigit(1);
                game.PressDigit(1);
                game.PressDigit(1);
                game.SubmitCode();
                yield return null;
            }

            Assert.AreEqual(SessionState.LockedDown, game.Session.State);

            game.RestartGame();
            yield return null;
            yield return null;

            var fresh = Object.FindFirstObjectByType<GameManager>();
            Assert.IsNotNull(fresh);
            Assert.AreNotSame(game, fresh);
            Assert.AreEqual(SessionState.Playing, fresh.Session.State);
            Assert.AreEqual(3, fresh.Session.AttemptsRemaining);
            Assert.IsFalse(fresh.Session.DoorUnlocked);
            Assert.IsFalse(fresh.Ui.End.IsVisible);
        }
    }
}
