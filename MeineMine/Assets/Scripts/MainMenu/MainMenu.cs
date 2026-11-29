using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Starts a new game or quits by the buttons of the main menu</summary>
    public class MainMenu : MonoBehaviour
    {
        // Scene of the game in the Build Profiles, loaded anew for every new game
        private const string GameScene = "Game";

        [SerializeField] private Button _newGameButton;
        [SerializeField] private Button _quitButton;

        private void OnEnable()
        {
            _newGameButton.onClick.AddListener(OnNewGameClicked);
            _quitButton.onClick.AddListener(OnQuitClicked);
        }

        private void OnDisable()
        {
            _newGameButton.onClick.RemoveListener(OnNewGameClicked);
            _quitButton.onClick.RemoveListener(OnQuitClicked);
        }

        private void OnNewGameClicked()
        {
            SceneManager.LoadScene(GameScene);
        }

        // Quits the build only, in the editor it does nothing
        private void OnQuitClicked()
        {
            Application.Quit();
        }
    }
}
