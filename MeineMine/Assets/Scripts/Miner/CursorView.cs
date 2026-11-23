using UnityEngine;

namespace MeineMine
{
    /// <summary>Frames the cell under the mouse and turns the frame red for a moment when an action there is rejected</summary>
    [RequireComponent(typeof(SpriteRenderer))]
    public class CursorView : MonoBehaviour
    {
        [SerializeField] private MinerInput _input;
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private MinerPlacing _placing;
        [SerializeField] private Screens _screens;
        [Tooltip("The sprite is white, this color tints it")]
        [SerializeField] private Color _color = Color.white;
        [Tooltip("Warning from the palette in GDD chapter 8")]
        [SerializeField] private Color _rejectedColor = new Color32(0xE8, 0x32, 0x3C, 0xFF);
        [Tooltip("Seconds the frame stays red after a rejected action")]
        [SerializeField] private float _rejectedTime = 0.2f;

        private SpriteRenderer _renderer;
        // Seconds left until the frame turns back from red
        private float _rejectedTimeLeft;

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
            _rejectedTimeLeft -= Time.deltaTime;
            _renderer.color = _rejectedTimeLeft > 0f ? _rejectedColor : _color;
        }

        private void OnDisable()
        {
            _digging.ActionRejected -= OnActionRejected;
            _placing.ActionRejected -= OnActionRejected;
        }

        private void OnActionRejected()
        {
            _rejectedTimeLeft = _rejectedTime;
        }
    }
}
