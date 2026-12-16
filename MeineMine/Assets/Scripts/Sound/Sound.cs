using UnityEngine;

namespace MeineMine
{
    /// <summary>A sound of the game with its own AudioSource, plays every time a little higher or lower</summary>
    [RequireComponent(typeof(AudioSource))]
    public abstract class Sound : MonoBehaviour
    {
        [Tooltip("Share of the pitch, a clip sounds at most this much higher or lower, 0 plays it the same every time")]
        [Range(0f, 0.5f)]
        [SerializeField] private float _pitchSpread = 0.1f;
        [Tooltip("Plays also under an open screen, which stops the sounds of the game")]
        [SerializeField] private bool _playsUnderScreens;

        private AudioSource _source;

        private void Awake()
        {
            _source = GetComponent<AudioSource>();
            _source.ignoreListenerPause = _playsUnderScreens;
        }

        /// <summary>At the full volume from the middle</summary>
        protected void Play(AudioClip clip)
        {
            Play(clip, 1f, 0f);
        }

        /// <summary>The volume is a share of the full one, the pan goes from -1 on the left to 1 on the right</summary>
        protected void Play(AudioClip clip, float volume, float pan)
        {
            _source.pitch = Random.Range(1f - _pitchSpread, 1f + _pitchSpread);
            _source.panStereo = pan;
            // On top of the clips still playing -> the end of the previous one is not cut off
            _source.PlayOneShot(clip, volume);
        }
    }
}
