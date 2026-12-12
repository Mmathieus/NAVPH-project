using System;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Opens a screen over the game, Esc steps back or opens the pause, a screen, a window or a blackout stops the game</summary>
    public class Screens : MonoBehaviour
    {
        // Action map of InputSystem_Actions with the controls of the game, the UI map keeps working
        private const string MinerMap = "Miner";

        [Tooltip("UI/Cancel, Esc")]
        [SerializeField] private InputActionReference _cancel;
        [Tooltip("Window over the game or over a screen")]
        [SerializeField] private Dialog _dialog;
        [Tooltip("Darkens the whole picture with the HUD behind a screen, a window has its own")]
        [SerializeField] private GameObject _dim;
        [Tooltip("Opened by Esc in the game")]
        [SerializeField] private GameObject _pauseMenu;
        [Tooltip("Settings/SettingsScreen, takes the place of the pause")]
        [SerializeField] private GameObject _settingsScreen;
        [Tooltip("Settings/SettingsScreen/BackButton, the same step back as Esc")]
        [SerializeField] private Button _settingsBackButton;
        [Tooltip("Shown after the blackout at the end of the game, Esc leaves it for the menu")]
        [SerializeField] private EndScreen _endScreen;
        [Tooltip("Over everything, after an accident the miner is rescued in its dark")]
        [SerializeField] private Blackout _blackout;
        [SerializeField] private Health _health;
        [SerializeField] private Rescue _rescue;
        [SerializeField] private GameSession _session;

        private InputActionMap _minerMap;
        private GameObject _openScreen;

        public bool IsOpen => _openScreen != null || _dialog.IsOpen || _blackout.IsPlaying;

        private void Awake()
        {
            // The project-wide actions, the same ones every InputActionReference of the game points to
            _minerMap = InputSystem.actions.FindActionMap(MinerMap, throwIfNotFound: true);
        }

        private void OnEnable()
        {
            _dialog.Opened += OnDialogOpened;
            _dialog.Closed += OnDialogClosed;
            _settingsBackButton.onClick.AddListener(StepBack);
            _health.AccidentHappened += OnAccidentHappened;
            _session.GameEnded += OnGameEnded;
        }

        // One press is one step back: the window, else the screen, else the pause opens.
        // Only here, a window reading Esc too would close itself and the screen under it with one press.
        // A blackout has nothing to step back from, Esc waits for its end.
        private void Update()
        {
            // Sounds of the game stop and go on with it, one that plays when a window or a blackout comes still ends
            AudioListener.pause = _openScreen != null && !_blackout.IsPlaying;
            if (!_cancel.action.WasPressedThisFrame() || _blackout.IsPlaying)
            {
                return;
            }
            if (_dialog.IsOpen)
            {
                _dialog.Close();
            }
            else if (_openScreen != null)
            {
                StepBack();
            }
            else
            {
                Open(_pauseMenu);
            }
        }

        private void OnDisable()
        {
            _dialog.Opened -= OnDialogOpened;
            _dialog.Closed -= OnDialogClosed;
            _settingsBackButton.onClick.RemoveListener(StepBack);
            _health.AccidentHappened -= OnAccidentHappened;
            _session.GameEnded -= OnGameEnded;
        }

        // Time, the sounds and the action maps are global and outlive the scene -> leaving for the menu takes no stopped game along
        private void OnDestroy()
        {
            Time.timeScale = 1f;
            AudioListener.pause = false;
            _minerMap.Enable();
        }

        public void Open(GameObject screen)
        {
            // Screens never overlap -> the settings take the place of the pause
            if (_openScreen != null)
            {
                _openScreen.SetActive(false);
            }
            _openScreen = screen;
            screen.SetActive(true);
            _dim.SetActive(true);
            StopGame();
        }

        public void OpenSettings()
        {
            Open(_settingsScreen);
        }

        public void Close()
        {
            _openScreen.SetActive(false);
            _openScreen = null;
            _dim.SetActive(false);
            ResumeGame();
        }

        /// <summary>The rescue as after an accident, the pause darkens with the stopped game and closes in the dark of the rescue</summary>
        public void RescueFromPause()
        {
            StartRescue(OnRescueFromPauseDark);
        }

        // The settings go back to the pause, the end screen to the menu, any other screen to the game
        private void StepBack()
        {
            if (_openScreen == _settingsScreen)
            {
                Open(_pauseMenu);
            }
            else if (_openScreen == _endScreen.gameObject)
            {
                _endScreen.LeaveForMenu();
            }
            else
            {
                Close();
            }
        }

        private void OnDialogOpened()
        {
            StopGame();
        }

        private void OnDialogClosed()
        {
            ResumeGame();
        }

        // The game stands from the accident on, the miner wakes up in front of the warehouse in the dark
        private void OnAccidentHappened()
        {
            StopGame();
            StartRescue(_rescue.RescueMiner);
        }

        // Every end darkens like an accident, the end screen shows at once after the dark.
        // StopGame turns off E too, which an open board screen keeps on to close it.
        // The end screen counts as open -> ResumeGame after the blackout leaves the game stopped.
        private void OnGameEnded()
        {
            StopGame();
            _blackout.Play(OpenEndScreen, ResumeGame);
        }

        // A rescue that would end the game ends it in its place -> the blackout knows from its start whether it brightens
        private void StartRescue(Action onDark)
        {
            if (_session.RescueEndsGame)
            {
                _session.EndByRescue();
            }
            else
            {
                _blackout.Play(onDark, ResumeGame);
            }
        }

        // In the dark -> the board open at a victory closes unseen
        private void OpenEndScreen()
        {
            Open(_endScreen.gameObject);
            _endScreen.Show();
        }

        // The blackout counts as open -> closing the pause leaves the game stopped
        private void OnRescueFromPauseDark()
        {
            Close();
            _rescue.RescueMiner();
        }

        // Everything that moves by Time.deltaTime stops, the UI runs on unscaled time
        private void StopGame()
        {
            Time.timeScale = 0f;
            _minerMap.Disable();
            // Disabling keeps a press of this frame -> a script reading the keys later in the frame would still act on it
            foreach (InputAction action in _minerMap)
            {
                action.Reset();
            }
        }

        // A window closed over a screen leaves the game stopped until the screen closes too
        private void ResumeGame()
        {
            if (IsOpen)
            {
                return;
            }
            Time.timeScale = 1f;
            _minerMap.Enable();
        }
    }
}
