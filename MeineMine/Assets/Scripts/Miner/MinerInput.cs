using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Turns the keys and the mouse of the player into commands for the miner</summary>
    public class MinerInput : MonoBehaviour
    {
        [Tooltip("Miner/Move, A and D walk, W and S climb a ladder")]
        [SerializeField] private InputActionReference _move;
        [Tooltip("UI/Point, the mouse on the screen in pixels, the UI map stays on behind a screen -> the cursor never loses the mouse")]
        [SerializeField] private InputActionReference _point;
        [Tooltip("Miner/Dig, the left mouse button")]
        [SerializeField] private InputActionReference _dig;
        [Tooltip("Miner/PlaceSupport, the right mouse button")]
        [SerializeField] private InputActionReference _placeSupport;
        [Tooltip("Miner/PlaceTorch, F")]
        [SerializeField] private InputActionReference _placeTorch;
        [Tooltip("Miner/PlaceLadder, R")]
        [SerializeField] private InputActionReference _placeLadder;
        [Tooltip("Miner/UseFirstAidKit, Q")]
        [SerializeField] private InputActionReference _useFirstAidKit;
        [Tooltip("Miner/Haul, C")]
        [SerializeField] private InputActionReference _haul;
        [Tooltip("Turns the mouse on the screen into a point in the world")]
        [SerializeField] private Camera _camera;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private MinerPlacing _placing;
        [SerializeField] private Health _health;
        [SerializeField] private Carriers _carriers;

        /// <summary>The Grid sits at the origin with cells of 1 unit -> the cell is the point rounded down</summary>
        public Vector2Int CursorCell => Vector2Int.FloorToInt(_camera.ScreenToWorldPoint(_point.action.ReadValue<Vector2>()));

        private void Update()
        {
            // A key gives -1 or 1 on its axis, two keys on both axes about 0.71 -> rounding keeps -1, 0 or 1
            Vector2 move = _move.action.ReadValue<Vector2>();
            _movement.Walk(Mathf.RoundToInt(move.x));
            _movement.Climb(Mathf.RoundToInt(move.y));
            if (_dig.action.IsPressed())
            {
                _digging.Dig(CursorCell);
            }
            else
            {
                _digging.StopDigging();
            }
            // One supply at a time, the ladder first -> two held keys do not take turns at placing.
            // A support only on a click, supports side by side are never needed, GDD 3.2.
            // A torch only on a press, a held key would replace the torch every frame and use up the supply.
            if (_placeLadder.action.IsPressed())
            {
                _placing.PlaceLadder(CursorCell);
            }
            else if (_placeSupport.action.WasPressedThisFrame())
            {
                _placing.PlaceSupport(CursorCell);
            }
            else if (_placeTorch.action.WasPressedThisFrame())
            {
                _placing.PlaceTorch(CursorCell);
            }
            // A held support button or torch key places nothing more, its rejection stays until the cursor leaves the cell
            else if (_placeSupport.action.IsPressed() || _placeTorch.action.IsPressed())
            {
                _placing.KeepAiming(CursorCell);
            }
            else
            {
                _placing.StopPlacing();
            }
            // One kit per press, a held Q does not use more
            if (_useFirstAidKit.action.WasPressedThisFrame())
            {
                _health.UseFirstAidKit();
            }
            // Only on a press, a held C would reject the basket it just sent as empty
            if (_haul.action.WasPressedThisFrame())
            {
                _carriers.Haul();
            }
        }
    }
}
