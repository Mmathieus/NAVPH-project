using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows the volumes on sliders and fullscreen on a switch, every change goes straight to Settings</summary>
    public class SettingsScreen : MonoBehaviour
    {
        [SerializeField] private Settings _settings;
        [Tooltip("From 0 to 100 with Whole Numbers")]
        [SerializeField] private Slider _musicSlider;
        [Tooltip("Number right of the music slider")]
        [SerializeField] private TMP_Text _musicVolume;
        [Tooltip("From 0 to 100 with Whole Numbers")]
        [SerializeField] private Slider _soundSlider;
        [Tooltip("Number right of the sound slider")]
        [SerializeField] private TMP_Text _soundVolume;
        [SerializeField] private Toggle _fullscreenToggle;

        // Screen mode on the switch, a click changes the mode only a few frames later
        private bool _shownFullscreen;

        // The screen is off in the scene and turns on only when it opens -> it shows the settings as they are at that moment
        private void OnEnable()
        {
            _musicSlider.onValueChanged.AddListener(OnMusicSliderChanged);
            _soundSlider.onValueChanged.AddListener(OnSoundSliderChanged);
            _fullscreenToggle.onValueChanged.AddListener(OnFullscreenToggleChanged);
            _musicSlider.SetValueWithoutNotify(_settings.MusicVolume);
            _musicVolume.text = _settings.MusicVolume.ToString();
            _soundSlider.SetValueWithoutNotify(_settings.SoundVolume);
            _soundVolume.text = _settings.SoundVolume.ToString();
            ShowFullscreen();
        }

        // Alt+Enter switches the mode too -> the switch follows every change of the mode
        private void Update()
        {
            if (_settings.IsFullscreen != _shownFullscreen)
            {
                ShowFullscreen();
            }
        }

        private void OnDisable()
        {
            _musicSlider.onValueChanged.RemoveListener(OnMusicSliderChanged);
            _soundSlider.onValueChanged.RemoveListener(OnSoundSliderChanged);
            _fullscreenToggle.onValueChanged.RemoveListener(OnFullscreenToggleChanged);
        }

        // Whole Numbers keep the value whole, the slider just passes it as a float
        private void OnMusicSliderChanged(float volume)
        {
            _settings.MusicVolume = Mathf.RoundToInt(volume);
            _musicVolume.text = _settings.MusicVolume.ToString();
        }

        private void OnSoundSliderChanged(float volume)
        {
            _settings.SoundVolume = Mathf.RoundToInt(volume);
            _soundVolume.text = _settings.SoundVolume.ToString();
        }

        // The switch already shows the click, Update leaves it alone until the mode really changes
        private void OnFullscreenToggleChanged(bool isOn)
        {
            _settings.IsFullscreen = isOn;
        }

        private void ShowFullscreen()
        {
            _shownFullscreen = _settings.IsFullscreen;
            _fullscreenToggle.SetIsOnWithoutNotify(_shownFullscreen);
        }
    }
}
