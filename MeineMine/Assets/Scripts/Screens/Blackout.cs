using System;
using System.Collections;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Darkens the whole picture, lets something happen in the dark and brightens the picture again</summary>
    [RequireComponent(typeof(Image))]
    public class Blackout : MonoBehaviour
    {
        [Tooltip("Seconds until the picture is dark, game.md §9")]
        [SerializeField] private float _darkenTime = 1f;
        [Tooltip("Seconds the picture stays fully dark, game.md §9")]
        [SerializeField] private float _darkTime = 0.5f;
        [Tooltip("Seconds until the picture is bright again, 0 shows it at once, game.md §9")]
        [SerializeField] private float _brightenTime;

        // Over the whole canvas, its color is the color of the blackout.
        // Only the Image is turned off, a turned off object would stop the coroutine.
        private Image _image;

        public bool IsPlaying => _image.enabled;

        private void Awake()
        {
            _image = GetComponent<Image>();
        }

        /// <summary>Runs on unscaled time -> it plays on while the caller keeps the game stopped</summary>
        public void Play(Action onDark, Action onBright)
        {
            _image.enabled = true;
            StartCoroutine(Run(onDark, onBright));
        }

        /// <summary>Darkens the picture and leaves it dark, the game has ended</summary>
        public void Darken()
        {
            _image.enabled = true;
            StartCoroutine(Fade(0f, 1f, _darkenTime));
        }

        private IEnumerator Run(Action onDark, Action onBright)
        {
            yield return Fade(0f, 1f, _darkenTime);
            // At the start of the dark -> the change and the jump of the camera stay hidden for all of it
            onDark();
            yield return new WaitForSecondsRealtime(_darkTime);
            yield return Fade(1f, 0f, _brightenTime);
            // Off before onBright -> whoever asks IsPlaying there sees the blackout over
            _image.enabled = false;
            onBright();
        }

        // Alpha from one value to the other in the given seconds, one step each frame
        private IEnumerator Fade(float from, float to, float time)
        {
            for (float elapsed = 0f; elapsed < time; elapsed += Time.unscaledDeltaTime)
            {
                SetAlpha(Mathf.Lerp(from, to, elapsed / time));
                yield return null;
            }
            SetAlpha(to);
        }

        private void SetAlpha(float alpha)
        {
            Color color = _image.color;
            color.a = alpha;
            _image.color = color;
        }
    }
}
