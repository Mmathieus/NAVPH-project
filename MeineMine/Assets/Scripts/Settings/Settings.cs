using UnityEngine;
using UnityEngine.Audio;

namespace MeineMine
{
    /// <summary>Keeps the volume of the music and the sounds between launches and switches between fullscreen and a window</summary>
    public class Settings : MonoBehaviour
    {
        // Full volume on a slider, also the volume before the player changes it
        private const int MaxVolume = 100;
        // Names of the volumes in PlayerPrefs, the same as their exposed parameters in the mixer
        private const string MusicVolumeName = "MusicVolume";
        private const string SoundVolumeName = "SoundVolume";
        // Lowest volume of a mixer group, silence
        private const float SilenceDecibels = -80f;
        // Title bar of a window in pixels, with room for display scaling up to 150 %
        private const int TitleBarHeight = 48;

        // Picture of the game, a window is its whole multiple
        private static readonly Vector2Int ReferenceResolution = new Vector2Int(640, 360);

        [Tooltip("Mixer with the groups Music and Sound")]
        [SerializeField] private AudioMixer _mixer;

        // Screen mode in the last frame, Alt+Enter changes it past IsFullscreen
        private bool _wasFullscreen;

        public int MusicVolume
        {
            get => PlayerPrefs.GetInt(MusicVolumeName, MaxVolume);
            set => SetVolume(MusicVolumeName, value);
        }

        public int SoundVolume
        {
            get => PlayerPrefs.GetInt(SoundVolumeName, MaxVolume);
            set => SetVolume(SoundVolumeName, value);
        }

        /// <summary>Unity remembers the screen mode between launches by itself, Alt+Enter switches it too</summary>
        public bool IsFullscreen
        {
            get => Screen.fullScreen;
            set
            {
                if (value)
                {
                    DisplayInfo display = Screen.mainWindowDisplayInfo;
                    Screen.SetResolution(display.width, display.height, FullScreenMode.FullScreenWindow);
                }
                else
                {
                    int scale = WindowScale();
                    Screen.SetResolution(ReferenceResolution.x * scale, ReferenceResolution.y * scale, FullScreenMode.Windowed);
                }
            }
        }

        private void Awake()
        {
            _wasFullscreen = Screen.fullScreen;
        }

        // The mixer applies its snapshot after Awake -> a volume set there would be lost
        private void Start()
        {
            ApplyVolume(MusicVolumeName, MusicVolume);
            ApplyVolume(SoundVolumeName, SoundVolume);
        }

        // Alt+Enter sizes the window from the Player settings -> the mode is set again as from the switch
        private void Update()
        {
            if (Screen.fullScreen != _wasFullscreen)
            {
                _wasFullscreen = Screen.fullScreen;
                IsFullscreen = _wasFullscreen;
            }
        }

        private void SetVolume(string name, int volume)
        {
            PlayerPrefs.SetInt(name, volume);
            ApplyVolume(name, volume);
        }

        // The slider is a share of the full wave, the mixer takes decibels -> 50 is -6 dB, 10 is -20 dB
        private void ApplyVolume(string name, int volume)
        {
            _mixer.SetFloat(name, volume == 0 ? SilenceDecibels : 20f * Mathf.Log10((float)volume / MaxVolume));
        }

        // Largest whole multiple of the picture that fits on the desktop without the taskbar, with the title bar above it
        private static int WindowScale()
        {
            RectInt desktop = Screen.mainWindowDisplayInfo.workArea;
            int scale = Mathf.Min(desktop.width / ReferenceResolution.x, (desktop.height - TitleBarHeight) / ReferenceResolution.y);
            // A display smaller than the picture still gets a window
            return Mathf.Max(scale, 1);
        }
    }
}
