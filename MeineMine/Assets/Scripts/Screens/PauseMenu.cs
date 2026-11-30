using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Buttons of the pause: back to the game, the settings and leaving for the menu</summary>
    public class PauseMenu : MonoBehaviour
    {
        // Scene of the main menu in the Build Profiles
        private const string MenuScene = "MainMenu";

        [SerializeField] private Screens _screens;
        [SerializeField] private Dialog _dialog;
        [SerializeField] private Button _continueButton;
        [SerializeField] private Button _settingsButton;
        [SerializeField] private Button _menuButton;
        [Tooltip("Asked in the window before leaving for the menu, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _leaveQuestion;

        private void OnEnable()
        {
            _continueButton.onClick.AddListener(OnContinueClicked);
            _settingsButton.onClick.AddListener(OnSettingsClicked);
            _menuButton.onClick.AddListener(OnMenuClicked);
        }

        private void OnDisable()
        {
            _continueButton.onClick.RemoveListener(OnContinueClicked);
            _settingsButton.onClick.RemoveListener(OnSettingsClicked);
            _menuButton.onClick.RemoveListener(OnMenuClicked);
        }

        // The same as Esc in the pause
        private void OnContinueClicked()
        {
            _screens.Close();
        }

        private void OnSettingsClicked()
        {
            _screens.OpenSettings();
        }

        // The game is not saved -> one misclick would throw it away without the question
        private void OnMenuClicked()
        {
            _dialog.Ask(_leaveQuestion, OnLeaveConfirmed);
        }

        // Screens gives back time and the controls as the scene goes
        private void OnLeaveConfirmed()
        {
            SceneManager.LoadScene(MenuScene);
        }
    }
}
