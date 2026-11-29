using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Lets each star of the menu blink now and then, at its own moment</summary>
    public class Stars : MonoBehaviour
    {
        [SerializeField] private Image[] _stars;
        [Tooltip("Seconds from one blink of a star to the next, each star takes one of them at random")]
        [SerializeField] private float[] _periods = { 4f, 8f };
        [Tooltip("Seconds a blink lasts, the star fades into the sky and back")]
        [SerializeField] private float _blinkTime = 0.3f;
        [Tooltip("Share of the star that fades into the sky in the middle of a blink")]
        [Range(0f, 1f)]
        [SerializeField] private float _fade = 0.8f;

        // Seconds from one blink to the next and the moment of a blink, for each star
        private float[] _starPeriods;
        private float[] _blinkMoments;

        private void Awake()
        {
            _starPeriods = new float[_stars.Length];
            _blinkMoments = new float[_stars.Length];
            for (int i = 0; i < _stars.Length; i++)
            {
                _starPeriods[i] = _periods[Random.Range(0, _periods.Length)];
                _blinkMoments[i] = Random.Range(0f, _starPeriods[i]);
            }
        }

        // Unscaled time -> the stars blink on under the end screen too, the background is not the game
        private void Update()
        {
            for (int i = 0; i < _stars.Length; i++)
            {
                // Seconds since the last blink, the star fades within half the blink time of the nearer one
                float since = Mathf.Repeat(Time.unscaledTime - _blinkMoments[i], _starPeriods[i]);
                Color color = _stars[i].color;
                color.a = 1f - _fade * Mathf.Max(0f, 1f - Mathf.Min(since, _starPeriods[i] - since) / (_blinkTime / 2f));
                _stars[i].color = color;
            }
        }
    }
}
