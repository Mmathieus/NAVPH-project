using UnityEngine;

namespace MeineMine
{
    /// <summary>Frames the cell under the mouse and turns the frame red when an action there is rejected</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class CursorView : MonoBehaviour
    {
        [SerializeField] private MinerInput _input;
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private MinerPlacing _placing;
        [SerializeField] private Screens _screens;
        [Tooltip("Red frame over the white one, shows after a rejected action")]
        [SerializeField] private RejectedOverlay _rejectedOverlay;

        private SpriteRenderer _renderer;

        private void Awake()
        {
            _renderer = GetComponent<SpriteRenderer>();
        }

        private void OnEnable()
        {
            _digging.ActionRejected += OnActionRejected;
            _placing.ActionRejected += OnActionRejected;
        }

        private void LateUpdate()
        {
            // An open screen turns off the controls of the game -> the frame would mark a cell for an action that cannot happen
            _renderer.enabled = !_screens.IsOpen;
            // The pivot of the sprite is in its middle, the cell starts at its bottom left corner
            transform.position = _input.CursorCell + new Vector2(0.5f, 0.5f);
            // Red while the held action stays rejected, a short click shows it for a moment
            _rejectedOverlay.IsHeld = _digging.IsRejected || _placing.IsRejected;
        }

        private void OnDisable()
        {
            _digging.ActionRejected -= OnActionRejected;
            _placing.ActionRejected -= OnActionRejected;
        }

        private void OnActionRejected()
        {
            _rejectedOverlay.Show();
        }
    }
}
