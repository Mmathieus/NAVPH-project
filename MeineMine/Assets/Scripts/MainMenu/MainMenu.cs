using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Starts a new game, opens the settings or quits by the buttons of the main menu</summary>
    public class MainMenu : MonoBehaviour
    {
        [SerializeField] private InputActionReference _cancel;
        [SerializeField] private GameObject _buttons;
        [SerializeField] private Button _newGameButton;
        [SerializeField] private Button _settingsButton;
        [SerializeField] private Button _quitButton;
        [SerializeField] private GameObject _dim;
        [SerializeField] private GameObject _settingsScreen;
        [SerializeField] private Button _settingsBackButton;

        private void OnEnable()
        {
            _newGameButton.onClick.AddListener(OnNewGameClicked);
            _settingsButton.onClick.AddListener(OnSettingsClicked);
            _quitButton.onClick.AddListener(OnQuitClicked);
            _settingsBackButton.onClick.AddListener(OnSettingsBackClicked);
        }

        // Esc is a step back -> it closes the settings, in the menu itself it has nowhere to go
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
            StartCoroutine(Leaving.LoadScene(SceneNames.Game));
        }

        private void OnSettingsClicked()
        {
            ShowSettings(true);
        }

        private void OnQuitClicked()
        {
            StartCoroutine(Leaving.Quit());
        }

        private void OnSettingsBackClicked()
        {
            ShowSettings(false);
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
