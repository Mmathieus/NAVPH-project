using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows its object, a red overlay, after a rejected action for a moment or while the player holds the action</summary>
    public class RejectedOverlay : MonoBehaviour
    {
        [Tooltip("Seconds the overlay shows at least, also after a short click")]
        [SerializeField] private float _duration = 0.2f;

        // Real time, an open screen stops the time of the game and the overlay would stay under it
        private float _hideTime;

        /// <summary>Set by the view every frame, a held overlay stays past its duration until the player lets go</summary>
        public bool IsHeld { get; set; }

        // An inactive object gets no Update -> it runs only while the overlay shows
        private void Update()
        {
            if (!IsHeld && Time.unscaledTime >= _hideTime)
            {
                gameObject.SetActive(false);
            }
        }

        /// <summary>Shows the overlay, again for the full duration when it already shows</summary>
        public void Show()
        {
            _hideTime = Time.unscaledTime + _duration;
            gameObject.SetActive(true);
        }
    }
}
