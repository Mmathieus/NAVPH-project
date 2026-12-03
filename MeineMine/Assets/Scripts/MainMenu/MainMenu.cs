using System;
using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Starts a new game, opens the settings or quits by the buttons of the main menu</summary>
    public class MainMenu : MonoBehaviour
    {
        // Enough for the picture of the click frame to reach the screen
        private const int FramesBeforeFreeze = 2;

        [Tooltip("UI/Cancel, Esc")]
        [SerializeField] private InputActionReference _cancel;
        [Tooltip("Parent of the buttons, hidden while the settings are open")]
        [SerializeField] private GameObject _buttons;
        [SerializeField] private Button _newGameButton;
        [SerializeField] private Button _settingsButton;
        [SerializeField] private Button _quitButton;
        [Tooltip("Darkens the menu under the settings like under the end screen")]
        [SerializeField] private GameObject _dim;
        [Tooltip("Settings/SettingsScreen, the screen of the Settings prefab")]
        [SerializeField] private GameObject _settingsScreen;
        [SerializeField] private Button _settingsBackButton;

        private void OnEnable()
        {
            _newGameButton.onClick.AddListener(OnNewGameClicked);
            _settingsButton.onClick.AddListener(OnSettingsClicked);
            _quitButton.onClick.AddListener(OnQuitClicked);
            _settingsBackButton.onClick.AddListener(OnSettingsBackClicked);
        }

        // Esc is a step back (game.md §9) -> it closes the settings, in the menu itself it has nowhere to go
        private void Update()
        {
            if (_settingsScreen.activeSelf && _cancel.action.WasPressedThisFrame())
            {
                ShowSettings(false);
            }
        }

        private void OnDisable()
        {
            _newGameButton.onClick.RemoveListener(OnNewGameClicked);
            _settingsButton.onClick.RemoveListener(OnSettingsClicked);
            _quitButton.onClick.RemoveListener(OnQuitClicked);
            _settingsBackButton.onClick.RemoveListener(OnSettingsBackClicked);
        }

        private void OnNewGameClicked()
        {
            StartCoroutine(RunAfterRelease(LoadGame));
        }

        private void OnSettingsClicked()
        {
            ShowSettings(true);
        }

        // Quits the build only, in the editor it does nothing
        private void OnQuitClicked()
        {
            StartCoroutine(RunAfterRelease(Application.Quit));
        }

        private void OnSettingsBackClicked()
        {
            ShowSettings(false);
        }

        private void LoadGame()
        {
            SceneManager.LoadScene(SceneNames.Game);
        }

        // Loading and quitting freeze the picture -> the released button is drawn first
        private IEnumerator RunAfterRelease(Action leave)
        {
            for (int frame = 0; frame < FramesBeforeFreeze; frame++)
            {
                yield return null;
            }
            leave();
        }

        // The settings take the place of the buttons, the frame covers the title on its board
        private void ShowSettings(bool isShown)
        {
            _buttons.SetActive(!isShown);
            _dim.SetActive(isShown);
            _settingsScreen.SetActive(isShown);
        }
    }
}
