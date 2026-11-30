using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Opens a screen over the game and closes it with Esc, a screen or a window stops time and the controls of the game</summary>
    public class Screens : MonoBehaviour
    {
        // Action map of InputSystem_Actions with the controls of the game, the UI map keeps working
        private const string MinerMap = "Miner";

        [Tooltip("UI/Cancel, Esc")]
        [SerializeField] private InputActionReference _cancel;
        [Tooltip("Window over the game or over a screen")]
        [SerializeField] private Dialog _dialog;

        private InputActionMap _minerMap;
        private GameObject _openScreen;

        public bool IsOpen => _openScreen != null || _dialog.IsOpen;

        private void Awake()
        {
            // The project-wide actions, the same ones every InputActionReference of the game points to
            _minerMap = InputSystem.actions.FindActionMap(MinerMap, throwIfNotFound: true);
        }

        private void OnEnable()
        {
            _dialog.Opened += OnDialogOpened;
            _dialog.Closed += OnDialogClosed;
        }

        // Only here, a window reading Esc too would close itself and the screen under it with one press
        private void Update()
        {
            if (!_cancel.action.WasPressedThisFrame())
            {
                return;
            }
            if (_dialog.IsOpen)
            {
                _dialog.Close();
            }
            else if (_openScreen != null)
            {
                Close();
            }
        }

        private void OnDisable()
        {
            _dialog.Opened -= OnDialogOpened;
            _dialog.Closed -= OnDialogClosed;
        }

        // Time and the action maps are global and outlive the scene -> leaving for the menu takes no stopped game along
        private void OnDestroy()
        {
            Time.timeScale = 1f;
            _minerMap.Enable();
        }

        public void Open(GameObject screen)
        {
            _openScreen = screen;
            screen.SetActive(true);
            StopGame();
        }

        public void Close()
        {
            _openScreen.SetActive(false);
            _openScreen = null;
            ResumeGame();
        }

        private void OnDialogOpened()
        {
            StopGame();
        }

        private void OnDialogClosed()
        {
            ResumeGame();
        }

        // Everything that moves by Time.deltaTime stops, the UI runs on unscaled time
        private void StopGame()
        {
            Time.timeScale = 0f;
            _minerMap.Disable();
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
