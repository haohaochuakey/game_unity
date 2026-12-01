using System;
using System.Collections;
using UnityEngine;
using TheLastRoom.Core;
using TheLastRoom.Player;
using TheLastRoom.UI;

namespace TheLastRoom.World
{
    /// <summary>
    /// Builds ROOM 01 at runtime and owns the Phase 1 play loop:
    /// explore, read the memo, enter the code, escape or lock down, restart.
    /// </summary>
    public sealed class GameManager : MonoBehaviour
    {
        public const string RootName = "THE LAST ROOM";

        private const string MemoTitle = "BIÊN BẢN BẢO TRÌ";
        private const string MemoBody =
            "Ban quản lý - ngày 14 tháng 3.\n\n" +
            "Cửa phía bắc đã được đặt lại mã sau buổi diễn tập. Mã mới: 4-7-1-2.\n\n" +
            "Đừng viết mã lên tường nữa. Nhập sai ba lần là hệ thống an ninh " +
            "phong tỏa căn phòng này vĩnh viễn.\n\n" +
            "Hành lang thoát hiểm nằm sau cửa phía bắc.";

        private enum Phase
        {
            Exploring,
            Reading,
            Keypad,
            Paused,
            Lockdown,
            Ended
        }

        private GameUi ui;
        private RoomKit kit;
        private DoorController door;
        private RoomLights lights;
        private AudioDirector sound;
        private PlayerController player;
        private PlayerInteractor interactor;
        private PlayerArms arms;
        private KeypadModel keypad;
        private Phase phase;
        private bool restarting;
        private bool memoRead;
        private bool hintNudged;
        private int hintLevel;
        private static bool diagnosticsClaimed;

        public GameSession Session { get; private set; }
        public GameUi Ui => ui;
        public Camera PlayerCamera { get; private set; }
        public bool IsDoorOpen => door != null && door.IsOpen;

        private void Awake()
        {
            Application.targetFrameRate = 60;
            Session = new GameSession(GameRules.DoorCode);
            keypad = new KeypadModel(GameRules.CodeLength);

            if (Shader.Find("Standard") == null)
            {
                Debug.LogError("SHADER_MISSING Standard");
            }

            kit = RoomBuilder.Build(transform, new RoomMaterials());
            BuildPlayer();
            BuildSystems();
            BuildUi();
            ConfigureEnvironment();
            Subscribe();

            ui.Hud.SetObjective("TÌM MÃ MỞ CỬA");
            ui.Hud.SetAttempts(Session.AttemptsRemaining, Session.MaxAttempts);
            ui.Hud.SetTimer(GameRules.FormatTime(0f));
            ui.Hud.ShowToast("Bạn tỉnh dậy, bị nhốt trong PHÒNG 01.", false, 3.4f);

            Debug.Log("THE LAST ROOM: Phase 1 booted. Code " + Session.Code +
                      ", " + Session.MaxAttempts + " attempts.");
            StartDiagnosticsIfRequested();
        }

        private void BuildPlayer()
        {
            var go = new GameObject("Player", typeof(CharacterController));
            go.transform.SetParent(transform, false);
            go.transform.SetPositionAndRotation(kit.PlayerSpawnPosition, kit.PlayerSpawnRotation);

            var controller = go.GetComponent<CharacterController>();
            controller.height = 1.78f;
            controller.radius = 0.3f;
            controller.center = new Vector3(0f, 0.9f, 0f);
            controller.slopeLimit = 45f;
            controller.stepOffset = 0.35f;
            controller.skinWidth = 0.02f;
            controller.minMoveDistance = 0f;

            var head = new GameObject("Head");
            head.tag = "MainCamera";
            head.transform.SetParent(go.transform, false);
            head.transform.localPosition = new Vector3(0f, 1.62f, 0f);

            var cam = head.AddComponent<Camera>();
            cam.fieldOfView = 68f;
            cam.nearClipPlane = 0.03f;
            cam.farClipPlane = 70f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.02f, 0.03f, 0.035f);
            PlayerCamera = cam;

            head.AddComponent<AudioListener>();
            interactor = head.AddComponent<PlayerInteractor>();

            player = go.AddComponent<PlayerController>();
            player.Configure(head.transform, cam);

            arms = head.AddComponent<PlayerArms>();
            arms.Configure(interactor);
        }

        private void BuildSystems()
        {
            door = kit.DoorPivot.gameObject.AddComponent<DoorController>();
            door.Configure(kit.DoorPivot, kit.DoorStatus);

            lights = kit.Root.gameObject.AddComponent<RoomLights>();
            lights.Configure(kit.FlickerLight, kit.AlarmLight, kit.AlarmDome);

            var audioGo = new GameObject("Audio");
            audioGo.transform.SetParent(transform, false);
            sound = audioGo.AddComponent<AudioDirector>();

            var exit = kit.ExitPoint.GetComponent<ExitTrigger>();
            if (exit != null)
            {
                exit.Entered += HandleExitReached;
            }
            else
            {
                Debug.LogError("THE LAST ROOM: exit trigger missing from the corridor.");
            }
        }

        private void BuildUi()
        {
            var go = new GameObject("UI");
            ui = go.AddComponent<GameUi>();
            ui.Configure(PlayerCamera, transform);
        }

        private void Subscribe()
        {
            kit.Note.Interacted += OpenNote;
            kit.Keypad.Interacted += OpenKeypad;
            kit.Door.Touched += TouchDoor;

            ui.Note.Closed += CloseNote;
            ui.Keypad.DigitPressed += PressDigit;
            ui.Keypad.ClearPressed += ClearEntry;
            ui.Keypad.SubmitPressed += SubmitCode;
            ui.Keypad.ClosePressed += CloseKeypad;
            ui.Pause.ResumePressed += ResumeGame;
            ui.Pause.RestartPressed += RestartGame;
            ui.Pause.QuitPressed += QuitGame;
            ui.End.RestartPressed += RestartGame;
            ui.End.QuitPressed += QuitGame;
        }

        private static void ConfigureEnvironment()
        {
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.28f, 0.31f, 0.34f);
            RenderSettings.ambientEquatorColor = new Color(0.17f, 0.19f, 0.21f);
            RenderSettings.ambientGroundColor = new Color(0.08f, 0.08f, 0.09f);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(0.035f, 0.05f, 0.055f);
            RenderSettings.fogStartDistance = 12f;
            RenderSettings.fogEndDistance = 42f;
        }

        private void Update()
        {
            if (phase == Phase.Exploring || phase == Phase.Reading || phase == Phase.Keypad)
            {
                if (Input.GetKeyDown(KeyCode.H))
                {
                    CycleHint();
                }
            }

            switch (phase)
            {
                case Phase.Exploring:
                    Session.Tick(Time.deltaTime);
                    interactor.Refresh();
                    ui.Hud.SetTimer(GameRules.FormatTime(Session.ElapsedSeconds));
                    ui.Hud.SetPrompt(interactor.Current != null ? interactor.Current.Prompt : string.Empty);

                    if (Input.GetKeyDown(KeyCode.E) || Input.GetMouseButtonDown(0))
                    {
                        interactor.Refresh(true);
                        if (interactor.Current != null)
                        {
                            arms.PlayReach();
                            interactor.Interact();
                        }
                    }

                    if (!memoRead && !hintNudged && Session.ElapsedSeconds > 40f)
                    {
                        hintNudged = true;
                        ui.Hud.ShowToast("Bí rồi? Nhấn H để xem gợi ý.", false, 5f);
                    }

                    if (Input.GetKeyDown(KeyCode.Escape))
                    {
                        PauseGame();
                    }

                    break;

                case Phase.Reading:
                    if (Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(KeyCode.Escape))
                    {
                        CloseNote();
                    }

                    break;

                case Phase.Keypad:
                    for (int digit = 0; digit <= 9; digit++)
                    {
                        if (Input.GetKeyDown((KeyCode)((int)KeyCode.Alpha0 + digit)) ||
                            Input.GetKeyDown((KeyCode)((int)KeyCode.Keypad0 + digit)))
                        {
                            PressDigit(digit);
                        }
                    }

                    if (Input.GetKeyDown(KeyCode.Backspace))
                    {
                        ClearEntry();
                    }

                    if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter))
                    {
                        SubmitCode();
                    }

                    if (Input.GetKeyDown(KeyCode.Escape))
                    {
                        CloseKeypad();
                    }

                    break;

                case Phase.Paused:
                    if (Input.GetKeyDown(KeyCode.Escape))
                    {
                        ResumeGame();
                    }

                    break;

                case Phase.Ended:
                    if (Input.GetKeyDown(KeyCode.R))
                    {
                        RestartGame();
                    }

                    break;
            }
        }

        public void OpenNote()
        {
            if (phase != Phase.Exploring)
            {
                return;
            }

            phase = Phase.Reading;
            memoRead = true;
            player.SetControlsEnabled(false);
            interactor.enabled = false;
            ui.Hud.SetPrompt(string.Empty);
            ui.Hint.Hide();
            ui.Note.Show(MemoTitle, MemoBody);
            sound.PlayPaper();
        }

        public void CloseNote()
        {
            if (phase != Phase.Reading)
            {
                return;
            }

            ui.Note.Hide();
            ResumeExploration();
        }

        public void OpenKeypad()
        {
            if (phase != Phase.Exploring)
            {
                return;
            }

            phase = Phase.Keypad;
            player.SetControlsEnabled(false);
            interactor.enabled = false;
            ui.Hud.SetPrompt(string.Empty);
            ui.Hud.HideToast();
            ui.Hint.Hide();
            keypad.Clear();
            ui.Keypad.Show(Session.AttemptsRemaining, Session.MaxAttempts);
        }

        public void CloseKeypad()
        {
            if (phase != Phase.Keypad)
            {
                return;
            }

            ui.Keypad.Hide();
            ResumeExploration();
        }

        public void PressDigit(int digit)
        {
            if (phase != Phase.Keypad || !keypad.Append(digit))
            {
                return;
            }

            ui.Keypad.SetEntry(keypad.Value);
            ui.Keypad.ClearError();
            sound.PlayKey();
        }

        public void ClearEntry()
        {
            if (phase != Phase.Keypad)
            {
                return;
            }

            keypad.Delete();
            ui.Keypad.SetEntry(keypad.Value);
            sound.PlayKey();
        }

        public void SubmitCode()
        {
            if (phase != Phase.Keypad)
            {
                return;
            }

            CodeResult result = Session.SubmitCode(keypad.Value);

            switch (result)
            {
                case CodeResult.Accepted:
                    GrantAccess();
                    break;

                case CodeResult.Wrong:
                    keypad.Clear();
                    ui.Keypad.SetEntry(string.Empty);
                    ui.Keypad.SetAttempts(Session.AttemptsRemaining, Session.MaxAttempts);
                    ui.Keypad.ShowError("Mã sai. Còn " + Session.AttemptsRemaining + "/" +
                                        Session.MaxAttempts + " lượt thử.");
                    ui.Hud.SetAttempts(Session.AttemptsRemaining, Session.MaxAttempts);
                    sound.PlayError();
                    break;

                case CodeResult.Incomplete:
                    ui.Keypad.ShowError("Nhập đủ bốn chữ số.");
                    break;

                case CodeResult.LockedOut:
                    ui.Keypad.Hide();
                    BeginLockdown("Ba lần nhập sai. Hệ thống an ninh đang phong tỏa căn phòng.");
                    break;
            }
        }

        private void GrantAccess()
        {
            ui.Keypad.Hide();
            door.Unlock();
            kit.Keypad.MarkGranted();
            kit.Door.SetOpen(true);
            sound.PlayUnlock();

            ui.Hud.SetObjective("BƯỚC QUA CỬA PHÍA BẮC");
            ui.Hud.SetAttempts(Session.AttemptsRemaining, Session.MaxAttempts);
            ui.Hud.ShowToast("Đã mở khóa. Cửa đang mở.");
            ResumeExploration();
        }

        public void PauseGame()
        {
            if (phase != Phase.Exploring)
            {
                return;
            }

            phase = Phase.Paused;
            player.SetControlsEnabled(false);
            interactor.enabled = false;
            ui.Hud.SetPrompt(string.Empty);
            ui.Hint.Hide();
            ui.Pause.Show();
        }

        public void ResumeGame()
        {
            if (phase != Phase.Paused)
            {
                return;
            }

            ui.Pause.Hide();
            ResumeExploration();
        }

        private void ResumeExploration()
        {
            phase = Phase.Exploring;
            player.SetControlsEnabled(true);
            interactor.enabled = true;
        }

        private void TouchDoor()
        {
            if (Session.DoorUnlocked)
            {
                ui.Hud.ShowToast("Cửa đã mở. Bước qua đi.");
                return;
            }

            sound.PlayError();
            ui.Hud.ShowToast("Cửa đang khóa. Bàn phím trên tường cần mã bốn chữ số.", true);
        }

        public void HandleExitReached()
        {
            if (phase == Phase.Ended || phase == Phase.Lockdown)
            {
                return;
            }

            ui.Note.Hide();
            ui.Keypad.Hide();

            if (!Session.MarkEscaped())
            {
                ui.Hud.ShowToast("Lối ra bị khóa cho tới khi mở cửa phía bắc.", true);
                return;
            }

            EndRun(true);
        }

        private void BeginLockdown(string message)
        {
            if (phase == Phase.Lockdown || phase == Phase.Ended)
            {
                return;
            }

            phase = Phase.Lockdown;
            player.SetControlsEnabled(false);
            interactor.enabled = false;
            ui.Hud.SetPrompt(string.Empty);
            ui.Note.Hide();
            ui.Hud.SetObjective("ĐANG PHONG TỎA");
            ui.Hud.ShowToast(message, true, 3.2f);
            lights.SetAlarm(true);
            sound.SetAlarm(true);
            StartCoroutine(LockdownRoutine());
        }

        private IEnumerator LockdownRoutine()
        {
            yield return new WaitForSecondsRealtime(2.6f);
            sound.SetAlarm(false);
            lights.SetAlarm(false);
            EndRun(false);
        }

        private void EndRun(bool escaped)
        {
            phase = Phase.Ended;
            player.SetControlsEnabled(false);
            interactor.enabled = false;
            ui.Hud.SetPrompt(string.Empty);
            ui.Hint.Hide();
            ui.Hud.SetObjective(escaped ? "BẠN ĐÃ THOÁT KHỎI PHÒNG 01" : "CĂN PHÒNG ĐÃ BỊ PHONG TỎA");
            ui.Hud.HideToast();

            string attempts = Session.AttemptsRemaining + " / " + Session.MaxAttempts;
            ui.End.Show(escaped, GameRules.FormatTime(Session.ElapsedSeconds), attempts);

            if (escaped)
            {
                sound.PlayWin();
                Debug.Log("THE LAST ROOM: escaped in " +
                          GameRules.FormatTime(Session.ElapsedSeconds) + " with " +
                          Session.AttemptsUsed + " failed attempts.");
            }
            else
            {
                Debug.Log("THE LAST ROOM: lockdown after " + Session.AttemptsUsed + " failed attempts.");
            }
        }

        private HintStage CurrentHintStage()
        {
            if (Session.DoorUnlocked)
            {
                return HintStage.LeaveRoom;
            }

            return memoRead ? HintStage.EnterCode : HintStage.FindMemo;
        }

        public void CycleHint()
        {
            HintStage stage = CurrentHintStage();
            if (!ui.Hint.IsVisible || ui.Hint.Stage != stage)
            {
                hintLevel = 0;
            }

            hintLevel++;
            if (hintLevel > HintBook.MaxLevel)
            {
                ui.Hint.Hide();
                hintLevel = 0;
                return;
            }

            hintNudged = true;
            ui.Hud.HideToast();
            ui.Hint.Show(stage, hintLevel);
        }

        /// <summary>Batch-mode helper: plays the interaction reach so screenshots show the hands moving.</summary>
        public void PulseArms()
        {
            arms.PlayReach();
        }

        /// <summary>Batch-mode helper: moves the player, refreshes the reticle and returns the prompt it found.</summary>
        public string ProbeFocus(Vector3 position, float yaw, float pitch)
        {
            player.Teleport(position, yaw, pitch);
            if (interactor == null)
            {
                return string.Empty;
            }

            interactor.Refresh(true);
            return interactor.Current != null ? interactor.Current.Prompt : string.Empty;
        }

        public void RestartGame()
        {
            if (restarting)
            {
                return;
            }

            restarting = true;
            var oldRoot = gameObject;
            oldRoot.SetActive(false);

            var fresh = new GameObject(RootName);
            fresh.SetActive(false);
            fresh.AddComponent<GameManager>();
            fresh.SetActive(true);

            Destroy(oldRoot);
        }

        public void QuitGame()
        {
            Debug.Log("THE LAST ROOM: quit requested.");
            Application.Quit();
        }

        private void StartDiagnosticsIfRequested()
        {
            string captureDirectory = null;
            bool benchmark = false;
            string[] args = Environment.GetCommandLineArgs();

            for (int i = 0; i < args.Length; i++)
            {
                if (args[i] == "-tlr-capture" && i + 1 < args.Length)
                {
                    captureDirectory = args[i + 1];
                }
                else if (args[i] == "-tlr-benchmark")
                {
                    benchmark = true;
                }
            }

            if (string.IsNullOrEmpty(captureDirectory) && !benchmark)
            {
                return;
            }

            if (diagnosticsClaimed)
            {
                return;
            }

            diagnosticsClaimed = true;
            var diagnosticsGo = new GameObject("Diagnostics");
            DontDestroyOnLoad(diagnosticsGo);
            diagnosticsGo.AddComponent<DiagnosticsRunner>().Begin(this, captureDirectory, benchmark);
        }
    }
}
