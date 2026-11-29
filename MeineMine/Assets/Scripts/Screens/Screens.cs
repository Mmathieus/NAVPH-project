using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Opens a screen over the game and closes it with Esc, an open screen stops time and the controls of the game</summary>
    public class Screens : MonoBehaviour
    {
        // Action map of InputSystem_Actions with the controls of the game, the UI map keeps working
        private const string MinerMap = "Miner";

        [Tooltip("UI/Cancel, Esc")]
        [SerializeField] private InputActionReference _cancel;

        private InputActionMap _minerMap;
        private GameObject _openScreen;

        public bool IsOpen => _openScreen != null;

        private void Awake()
        {
            // The project-wide actions, the same ones every InputActionReference of the game points to
            _minerMap = InputSystem.actions.FindActionMap(MinerMap, throwIfNotFound: true);
        }

        private void Update()
        {
            if (IsOpen && _cancel.action.WasPressedThisFrame())
            {
                Close();
            }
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
            // Everything that moves by Time.deltaTime stops, the UI runs on unscaled time
            Time.timeScale = 0f;
            _minerMap.Disable();
        }

        public void Close()
        {
            _openScreen.SetActive(false);
            _openScreen = null;
            Time.timeScale = 1f;
            _minerMap.Enable();
        }
    }
}
