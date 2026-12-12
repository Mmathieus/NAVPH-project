using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace MeineMine
{
    /// <summary>Plays the track of the menu or the tracks of the game in turn, lives on while the scenes change</summary>
    [RequireComponent(typeof(AudioSource))]
    public partial class MusicPlayer : MonoBehaviour
    {
        [Tooltip("Repeats in the menu and on the end screen")]
        [SerializeField] private AudioClip _menuTrack;
        [Tooltip("Play in this order in the game, the first one is random")]
        [SerializeField] private AudioClip[] _gameTracks;
        [Tooltip("Seconds until the music is silent when the menu and the game change")]
        [SerializeField] private float _fadeOutTime = 1.5f;
        [Tooltip("Seconds until the new music has the full volume, also between the surface and the mine")]
        [SerializeField] private float _fadeTime = 2f;
        [Tooltip("Seconds of silence between the music of the menu and the game")]
        [SerializeField] private float _silenceTime = 0.5f;
        [Tooltip("Seconds between two tracks of the game")]
        [Min(0.1f)]
        [SerializeField] private float _trackGap = 5f;
        [Tooltip("Decibels the music of the game is quieter by in the mine, 10 sound like half")]
        [SerializeField] private float _mineDecibels = 10f;

        private AudioSource _source;
        // The menu track was chosen last, it may still wait for the end of the fade
        private bool _isMenu;
        private bool _isFadingOut;
        // Shares of the volume from 0 to 1
        private float _trackFade;
        private float _blackoutFade = 1f;
        // 0 on the surface, 1 in the mine
        private float _mineShare;

        /// <summary>The only player, the scenes have no link to it as it comes from the first one opened</summary>
        public static MusicPlayer Instance { get; private set; }
        /// <summary>Set by the game, the menu track ignores it</summary>
        public bool IsInMine { get; set; }
        /// <summary>Darkness of the blackout from 0 to 1, set by the game</summary>
        public float Darkness { get; set; }

        // One frame as long as the loading of a scene would end a fade at once
        private static float FrameTime => Mathf.Min(Time.unscaledDeltaTime, Time.maximumDeltaTime);

        // Play mode starts without a domain reload -> a static value would stay from the last run.
        // Unity generates the call of the method into another part of the class, that is why the class is partial.
        [OnEnteringPlayMode]
        private static void ResetInstance()
        {
            Instance = null;
        }

        // Both scenes have a copy -> the music plays in either one opened first
        private void Awake()
        {
            if (Instance != null)
            {
                // Destroy waits for the end of the frame, a copy turned off does nothing until then
                gameObject.SetActive(false);
                Destroy(gameObject);
                return;
            }
            Instance = this;
            DontDestroyOnLoad(gameObject);
            _source = GetComponent<AudioSource>();
            // An open screen stops only the sounds of the game, the music plays on
            _source.ignoreListenerPause = true;
            _source.volume = 0f;
        }

        private void OnEnable()
        {
            SceneManager.sceneLoaded += OnSceneLoaded;
        }

        private void Update()
        {
            float step = FrameTime / _fadeTime;
            bool isQuieter = IsInMine && _source.clip != _menuTrack;
            // Nobody hears a jump in silence -> after an accident the music comes back as loud as on the surface
            _mineShare = Mathf.MoveTowards(_mineShare, isQuieter ? 1f : 0f, _source.volume > 0f ? step : 1f);
            _trackFade = _isFadingOut
                ? Mathf.MoveTowards(_trackFade, 0f, FrameTime / _fadeOutTime)
                : Mathf.MoveTowards(_trackFade, 1f, step);
            // Fades together with the picture, comes back slowly after it
            _blackoutFade = Mathf.Min(_blackoutFade + step, 1f - Darkness);
            _source.volume = _trackFade * _blackoutFade * Mathf.Pow(10f, -_mineDecibels * _mineShare / 20f);
        }

        private void OnDisable()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
        }

        /// <summary>Does nothing when the menu track already plays -> from the end screen it goes on into the menu</summary>
        public void PlayMenu()
        {
            if (_isMenu)
            {
                return;
            }
            _isMenu = true;
            StopAllCoroutines();
            StartCoroutine(RepeatMenuTrack());
        }

        private void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            if (scene.name == SceneNames.MainMenu)
            {
                PlayMenu();
            }
            else
            {
                PlayGame();
            }
        }

        private void PlayGame()
        {
            _isMenu = false;
            StopAllCoroutines();
            StartCoroutine(PlayGameTracks());
        }

        private IEnumerator RepeatMenuTrack()
        {
            yield return FadeOut();
            _source.loop = true;
            Play(_menuTrack);
        }

        // The tracks begin and end by themselves -> only the first one fades in, after the menu
        private IEnumerator PlayGameTracks()
        {
            yield return FadeOut();
            _source.loop = false;
            int track = Random.Range(0, _gameTracks.Length);
            while (true)
            {
                Play(_gameTracks[track]);
                // The source may stop for a moment when the window loses focus.
                // Only silence as long as the gap is the end of the track.
                float silence = 0f;
                while (silence < _trackGap)
                {
                    yield return null;
                    silence = _source.isPlaying ? 0f : silence + FrameTime;
                }
                track = (track + 1) % _gameTracks.Length;
            }
        }

        // Waits for the volume, not for the time -> in the dark of a blackout the track changes at once
        private IEnumerator FadeOut()
        {
            // Nothing has played since the launch -> the first track starts without the silence
            if (_source.clip == null)
            {
                yield break;
            }
            _isFadingOut = true;
            while (_source.volume > 0f)
            {
                yield return null;
            }
            _source.Stop();
            yield return new WaitForSecondsRealtime(_silenceTime);
            _trackFade = 0f;
            _isFadingOut = false;
        }

        private void Play(AudioClip track)
        {
            _source.clip = track;
            _source.Play();
        }
    }
}
