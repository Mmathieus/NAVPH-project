using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Plays a click for every button and switch of the scene, also for those on screens that are still closed</summary>
    public class ClickSound : Sound
    {
        [Tooltip("Canvas with all the buttons of the scene")]
        [SerializeField] private GameObject _canvas;
        [SerializeField] private AudioClip _clip;

        private Button[] _buttons;
        private Toggle[] _toggles;

        // The sound is not on the button itself -> a button that closes its own screen would cut its click off
        private void OnEnable()
        {
            _buttons = _canvas.GetComponentsInChildren<Button>(includeInactive: true);
            _toggles = _canvas.GetComponentsInChildren<Toggle>(includeInactive: true);
            foreach (Button button in _buttons)
            {
                button.onClick.AddListener(OnClicked);
            }
            foreach (Toggle toggle in _toggles)
            {
                toggle.onValueChanged.AddListener(OnToggleChanged);
            }
        }

        private void OnDisable()
        {
            foreach (Button button in _buttons)
            {
                button.onClick.RemoveListener(OnClicked);
            }
            foreach (Toggle toggle in _toggles)
            {
                toggle.onValueChanged.RemoveListener(OnToggleChanged);
            }
        }

        private void OnToggleChanged(bool isOn)
        {
            OnClicked();
        }

        private void OnClicked()
        {
            Play(_clip);
        }
    }
}
