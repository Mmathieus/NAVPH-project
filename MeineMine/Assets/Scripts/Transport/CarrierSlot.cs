using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows one carrier in the HUD, idle or on his trip with a countdown and an arrow, red when key 1 is rejected</summary>
    public class CarrierSlot : MonoBehaviour
    {
        [SerializeField] private Image _icon;
        [Tooltip("CarrierIcon_0, on his trip with the basket")]
        [SerializeField] private Sprite _onTripIcon;
        [Tooltip("CarrierIcon_1, waits with the miner")]
        [SerializeField] private Sprite _idleIcon;
        [Tooltip("CarrierIcon_2, waits and no route leads to the miner")]
        [SerializeField] private Sprite _noRouteIcon;
        [Tooltip("Seconds left of the way under the arrow, for example 12 s")]
        [SerializeField] private TMP_Text _countdown;
        [Tooltip("Shows instead of the countdown while he waits, voľný")]
        [SerializeField] private string _idleText;
        [Tooltip("Direction of his trip, hidden while he waits")]
        [SerializeField] private Image _arrow;
        [Tooltip("ArrowIcon_0, up to the warehouse")]
        [SerializeField] private Sprite _upArrow;
        [Tooltip("ArrowIcon_1, down back to the miner")]
        [SerializeField] private Sprite _downArrow;
        [Tooltip("Red over the slot under its icon and texts, shows after a rejected key 1")]
        [SerializeField] private RejectedOverlay _rejectedOverlay;

        /// <summary>Draws the carrier as he is now, isHaulHeld keeps a rejection red</summary>
        public void Show(Carrier carrier, bool isCrossed, bool isHaulHeld)
        {
            gameObject.SetActive(true);
            _rejectedOverlay.IsHeld = isHaulHeld;
            _arrow.enabled = !carrier.IsIdle;
            if (carrier.IsIdle)
            {
                _icon.sprite = isCrossed ? _noRouteIcon : _idleIcon;
                _countdown.text = _idleText;
            }
            else
            {
                // Up it counts to the warehouse, down the stop and the way back to the miner (game.md §9)
                bool isGoingUp = Time.time < carrier.ArrivalTime;
                _icon.sprite = _onTripIcon;
                _arrow.sprite = isGoingUp ? _upArrow : _downArrow;
                // Rounded up as a countdown -> 1 s is the last second
                _countdown.text = $"{Mathf.CeilToInt((isGoingUp ? carrier.ArrivalTime : carrier.ReturnTime) - Time.time)} s";
            }
        }

        public void Hide()
        {
            gameObject.SetActive(false);
        }

        public void Reject()
        {
            _rejectedOverlay.Show();
        }
    }
}
