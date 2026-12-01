using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Buttons of the pause: back to the game, the settings, leaving for the menu, the rescue and the free rescues left</summary>
    public class PauseMenu : MonoBehaviour
    {
        // Scene of the main menu in the Build Profiles
        private const string MenuScene = "MainMenu";

        [SerializeField] private Screens _screens;
        [SerializeField] private Dialog _dialog;
        [SerializeField] private Rescue _rescue;
        [SerializeField] private GameSession _session;
        [SerializeField] private Button _continueButton;
        [SerializeField] private Button _settingsButton;
        [SerializeField] private Button _menuButton;
        [SerializeField] private Button _rescueButton;
        [Tooltip("Label of the rescue button, its child")]
        [SerializeField] private TMP_Text _rescueText;
        [Tooltip("Count of the free rescues left over the rescue button, after its label")]
        [SerializeField] private TMP_Text _freeRescues;
        [Tooltip("Asked in the window before leaving for the menu, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _leaveQuestion;
        [Tooltip("On the rescue button before the coin and the money it takes")]
        [SerializeField] private string _rescueLabel;
        [Tooltip("After the money, when a free rescue pays the rest")]
        [SerializeField] private string _freeRescueSuffix;
        [Tooltip("On the rescue button when the rescue ends the game")]
        [SerializeField] private string _giveUpLabel;
        [Tooltip("Asked in the window before giving up, each sentence on its own line")]
        [TextArea]
        [SerializeField] private string _giveUpQuestion;
        [Tooltip("Multiplies the coin on the disabled rescue button, DISABLED_COIN_TINT in art/screens.py")]
        [SerializeField] private Color _disabledCoinTint = new Color32(0x7F, 0x91, 0xFF, 0xFF);

        private void OnEnable()
        {
            _continueButton.onClick.AddListener(OnContinueClicked);
            _settingsButton.onClick.AddListener(OnSettingsClicked);
            _menuButton.onClick.AddListener(OnMenuClicked);
            _rescueButton.onClick.AddListener(OnRescueClicked);
            ShowRescue();
        }

        private void OnDisable()
        {
            _continueButton.onClick.RemoveListener(OnContinueClicked);
            _settingsButton.onClick.RemoveListener(OnSettingsClicked);
            _menuButton.onClick.RemoveListener(OnMenuClicked);
            _rescueButton.onClick.RemoveListener(OnRescueClicked);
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

        // Giving up ends the game -> asked first like leaving for the menu.
        // Áno goes the same way as a rescue, Screens ends the game in its place.
        private void OnRescueClicked()
        {
            if (_session.RescueEndsGame)
            {
                _dialog.Ask(_giveUpQuestion, _screens.RescueFromPause);
            }
            else
            {
                _screens.RescueFromPause();
            }
        }

        // The button tells beforehand what the rescue does (game.md §9).
        // The game stands while the pause is open -> set once as it opens, also on the way back from the settings.
        private void ShowRescue()
        {
            // The count explains a button that spends a free rescue
            _freeRescues.text = _rescue.FreeRescues.ToString();
            _rescueButton.interactable = _rescue.CanBeCalled;
            if (_session.RescueEndsGame)
            {
                _rescueText.text = _giveUpLabel;
                return;
            }
            string money = MoneyText.Of(_rescue.Payment, _rescue.CanBeCalled ? Color.white : _disabledCoinTint);
            string suffix = _rescue.NeedsFreeRescue ? $" {_freeRescueSuffix}" : "";
            _rescueText.text = $"{_rescueLabel} {money}{suffix}";
        }
    }
}
