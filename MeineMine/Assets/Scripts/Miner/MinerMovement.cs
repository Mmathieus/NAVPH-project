using UnityEngine;

namespace MeineMine
{
    /// <summary>Walks the miner sideways through the empty cells of World, up a step and down by falling</summary>
    public class MinerMovement : MonoBehaviour
    {
        private enum Motion
        {
            Walking,
            SteppingUp,
            Falling,
        }

        // Blocks, the trunk of the sprite is 12 px wide -> the miner fits into a shaft 1 block wide
        private const float BodyHalfWidth = 0.375f;
        // Blocks, under 1 block a frame the body cannot skip a wall or a floor 1 block thick even when a frame lags
        private const float MaxDistancePerFrame = 0.9f;
        // Blocks, 1 px of the sprites at 16 px per block
        private const float Pixel = 1f / 16f;

        [SerializeField] private World _world;
        [Tooltip("Blocks per second")]
        [SerializeField] private float _walkSpeed = 5f;
        [Tooltip("Blocks per second squared, how fast the fall speeds up")]
        [SerializeField] private float _fallAcceleration = 50f;
        [Tooltip("Blocks per second, the fall gets no faster")]
        [SerializeField] private float _maxFallSpeed = 20f;
        [Tooltip("Seconds, how long the body takes to rise by the 1 block of a step")]
        [SerializeField] private float _stepUpTime = 0.15f;
        [Tooltip("Column where the miner starts on the surface, in front of the warehouse")]
        [SerializeField] private int _spawnColumn = 60;

        // Row of the feet, the body takes it and the row above.
        // While stepping up or falling the feet are less than 1 block under the floor of this row.
        private int _row;
        // -1 left, 0 none, 1 right
        private int _walkDirection;
        private Motion _motion;
        // From 0 at the lower floor to 1 on the step
        private float _stepUpProgress;
        // Where the step-up ends, the middle of the body 1 px past the edge of the step -> the step is the floor under the middle
        private float _stepUpX;
        // Blocks per second
        private float _fallSpeed;

        /// <summary>Cell of the feet, in the column under the middle of the body</summary>
        public Vector2Int Cell => new Vector2Int(Mathf.FloorToInt(transform.position.x), _row);
        /// <summary>-1 left, 0 none, 1 right, the direction the player holds even when a wall stops the miner</summary>
        public int WalkDirection => _walkDirection;
        public bool IsFalling => _motion == Motion.Falling;

        private void OnEnable()
        {
            _world.Filled += OnFilled;
        }

        private void Update()
        {
            switch (_motion)
            {
                case Motion.Walking:
                    WalkSideways();
                    break;
                case Motion.SteppingUp:
                    StepUp();
                    break;
                case Motion.Falling:
                    Fall();
                    break;
            }
        }

        private void OnDisable()
        {
            _world.Filled -= OnFilled;
        }

        /// <summary>-1 walks left, 1 right, 0 stops at once, a step-up and a fall ignore it</summary>
        public void Walk(int direction)
        {
            _walkDirection = direction;
        }

        private void OnFilled()
        {
            // The top row of the world is the surface -> the miner stands in the row above it.
            // The Grid sits at the origin with cells of 1 unit -> the middle of column x is x + 0.5.
            _row = _world.Height;
            transform.position = new Vector2(_spawnColumn + 0.5f, _row);
        }

        private void WalkSideways()
        {
            float x = transform.position.x + _walkDirection * Mathf.Min(_walkSpeed * Time.deltaTime, MaxDistancePerFrame);
            // Column the front edge of the body walks into
            int column = Mathf.FloorToInt(x + _walkDirection * BodyHalfWidth);
            if (CanStepUp(column))
            {
                StartSteppingUp(column);
                return;
            }
            if (!CanStand(new Vector2Int(column, _row)))
            {
                x = FlushAgainst(column);
            }
            transform.position = new Vector2(x, _row);
            // The miner walked past an edge or the floor under the miner was dug
            if (!HasFloor())
            {
                _motion = Motion.Falling;
                _fallSpeed = 0f;
            }
        }

        // A step is 1 block high and the body rises only with an empty cell above the head.
        // The body is still in the column behind the step -> the head is there.
        private bool CanStepUp(int column)
        {
            return !_world.IsEmpty(new Vector2Int(column, _row))
                && CanStand(new Vector2Int(column, _row + 1))
                && _world.IsEmpty(new Vector2Int(column - _walkDirection, _row + 2));
        }

        // x of the body flush against the column it walks into
        private float FlushAgainst(int column)
        {
            return _walkDirection > 0 ? column - BodyHalfWidth : column + 1 + BodyHalfWidth;
        }

        private void StartSteppingUp(int column)
        {
            _row++;
            _stepUpX = column + 0.5f - _walkDirection * (0.5f - Pixel);
            _motion = Motion.SteppingUp;
            _stepUpProgress = 0f;
            transform.position = new Vector2(FlushAgainst(column), _row - 1);
        }

        // Finishes even when the player lets go of the key, the body never stays half up
        private void StepUp()
        {
            _stepUpProgress = Mathf.Min(_stepUpProgress + Time.deltaTime / _stepUpTime, 1f);
            // Eases out, fast off the lower floor and slow onto the step -> the feet get over the edge of the step early
            float y = _row - 1 + (1f - (1f - _stepUpProgress) * (1f - _stepUpProgress));
            // Onto the step at walking speed while rising
            float x = Mathf.MoveTowards(transform.position.x, _stepUpX, _walkSpeed * Time.deltaTime);
            transform.position = new Vector2(x, y);
            // MoveTowards ends exactly on its target
            if (_stepUpProgress >= 1f && x == _stepUpX)
            {
                _motion = Motion.Walking;
            }
        }

        // Down with no steering in the air, the body only finishes its step into the column under its middle
        private void Fall()
        {
            _fallSpeed = Mathf.Min(_fallSpeed + _fallAcceleration * Time.deltaTime, _maxFallSpeed);
            float x = transform.position.x;
            int column = Mathf.FloorToInt(x);
            // Fully in the column the body does not overlap the blocks beside the hole
            x = Mathf.MoveTowards(x, Mathf.Clamp(x, column + BodyHalfWidth, column + 1 - BodyHalfWidth), _walkSpeed * Time.deltaTime);
            float y = transform.position.y - Mathf.Min(_fallSpeed * Time.deltaTime, MaxDistancePerFrame);
            transform.position = new Vector2(x, y);
            // The feet got down to the floor of the row below -> the miner is in that row now
            if (y <= _row - 1)
            {
                _row--;
                if (HasFloor())
                {
                    _motion = Motion.Walking;
                    transform.position = new Vector2(x, _row);
                }
            }
        }

        // The body is 2 blocks high
        private bool CanStand(Vector2Int cell)
        {
            return _world.IsEmpty(cell) && _world.IsEmpty(cell + Vector2Int.up);
        }

        // A block under the cell of the feet
        private bool HasFloor()
        {
            return !_world.IsEmpty(Cell + Vector2Int.down);
        }
    }
}
