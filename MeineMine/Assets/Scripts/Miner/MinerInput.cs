using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Turns the keys and the mouse of the player into commands for the miner</summary>
    public class MinerInput : MonoBehaviour
    {
        [Tooltip("Miner/Move, A and D walk")]
        [SerializeField] private InputActionReference _move;
        [Tooltip("Miner/Point, the mouse on the screen in pixels")]
        [SerializeField] private InputActionReference _point;
        [Tooltip("Miner/Dig, the left mouse button")]
        [SerializeField] private InputActionReference _dig;
        [Tooltip("Miner/PlaceLadder, R")]
        [SerializeField] private InputActionReference _placeLadder;
        [Tooltip("Turns the mouse on the screen into a point in the world")]
        [SerializeField] private Camera _camera;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private MinerPlacing _placing;

        // The Grid sits at the origin with cells of 1 unit -> the cell is the point rounded down
        public Vector2Int CursorCell => Vector2Int.FloorToInt(_camera.ScreenToWorldPoint(_point.action.ReadValue<Vector2>()));

        private void Update()
        {
            // Keys give x exactly -1, 0 or 1
            _movement.Walk(Mathf.RoundToInt(_move.action.ReadValue<Vector2>().x));
            if (_dig.action.IsPressed())
            {
                _digging.Dig(CursorCell);
            }
            else
            {
                _digging.StopDigging();
            }
            if (_placeLadder.action.IsPressed())
            {
                _placing.PlaceLadder(CursorCell);
            }
            else
            {
                _placing.StopPlacing();
            }
        }
    }
}
