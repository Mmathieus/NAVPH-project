using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Moves the miner through the empty cells of World by walking, stepping up, climbing and falling, a high fall hurts</summary>
    public class MinerMovement : MonoBehaviour
    {
        private enum Motion
        {
            Walking,
            SteppingUp,
            Climbing,
            Falling,
        }

        // Blocks, the torso of the sprite is 12 px wide -> the miner fits into a shaft 1 block wide
        private const float BodyHalfWidth = 0.375f;
        // Blocks, under 1 block a frame the body cannot skip a wall or a floor 1 block thick even when a frame lags
        private const float MaxDistancePerFrame = 0.9f;
        // Blocks, 1 px of the sprites at 16 px per block
        private const float Pixel = 1f / 16f;

        [SerializeField] private World _world;
        [SerializeField] private Health _health;
        [Tooltip("Blocks per second")]
        [SerializeField] private float _walkSpeed = 5f;
        [Tooltip("Blocks per second, up and down a ladder")]
        [SerializeField] private float _climbSpeed = 2.5f;
        [Tooltip("Blocks per second squared, how fast the fall speeds up")]
        [SerializeField] private float _fallAcceleration = 75f;
        [Tooltip("Blocks per second, the fall gets no faster")]
        [SerializeField] private float _maxFallSpeed = 20f;
        [Tooltip("Blocks, a fall this high or lower does not hurt, GDD chapter 4")]
        [SerializeField] private int _safeFallHeight = 4;
        [Tooltip("Points of health for each block of the fall above the safe height")]
        [SerializeField] private int _fallDamagePerBlock = 10;
        [Tooltip("Seconds, how long the body takes to rise by the 1 block of a step")]
        [SerializeField] private float _stepUpTime = 0.17f;
        [Tooltip("Column where the miner starts on the surface, next to the contract board on its left")]
        [SerializeField] private int _spawnColumn = 67;

        // Row of the feet, the body takes it and the row above.
        // While stepping up or falling the feet are less than 1 block under the floor of this row.
        // While climbing the feet stop anywhere, this is the nearest whole row.
        private int _row;
        // -1 left, 0 none, 1 right
        private int _walkDirection;
        // -1 down, 0 none, 1 up
        private int _climbDirection;
        // W or S went down in this frame, it was not held before
        private bool _isClimbPressed;
        private Motion _motion;
        // From 0 at the lower floor to 1 on the step
        private float _stepUpProgress;
        // x where the step-up ends, the middle of the body 1 px past the edge of the step -> the step is the floor under the middle
        private float _stepUpX;
        // Blocks per second
        private float _fallSpeed;
        // Row of the feet where the fall started, the height of the fall counts from it
        private int _fallStartRow;
        private Vector2 _lastMove;

        /// <summary>Cell of the feet, in the column under the middle of the body</summary>
        public Vector2Int Cell => new Vector2Int(Mathf.FloorToInt(transform.position.x), _row);
        /// <summary>Cell where the feet stand or a fall ends, the first one down from Cell that a block or a rung holds</summary>
        public Vector2Int LandingCell
        {
            get
            {
                Vector2Int cell = Cell;
                // The world edge is a floor under the bottom -> the search always ends
                while (!IsHeld(cell))
                {
                    cell += Vector2Int.down;
                }
                return cell;
            }
        }
        /// <summary>Blocks from the surface down to the feet, 0 on the surface, the depth of the block the miner stands on</summary>
        public int Depth => _world.DepthOf(Cell) + 1;
        /// <summary>-1 left, 0 none, 1 right, the direction the player holds even when a wall stops the miner</summary>
        public int WalkDirection => _walkDirection;
        public bool IsFalling => _motion == Motion.Falling;
        /// <summary>A ladder holds the miner: between rows, or on a rung at the feet with no block under them</summary>
        public bool IsClimbing => _motion == Motion.Climbing || (_motion == Motion.Walking && _world.HasLadder(Cell) && !HasFloor());
        /// <summary>Stands between walls too high to step up with room above the head -> a ladder leads out</summary>
        public bool IsInShaft => Depth > 0 && IsOnBlock() && _world.IsEmpty(Cell + 2 * Vector2Int.up) && EndsAtWall(-1) && EndsAtWall(1);
        /// <summary>Blocks the miner moved in the last Update, being placed at the start of the game is no move</summary>
        public Vector2 LastMove => _lastMove;
        public float FallAcceleration => _fallAcceleration;
        public float MaxFallSpeed => _maxFallSpeed;
        /// <summary>The miner woke up somewhere else after a rescue, the camera jumps there</summary>
        public event Action WokeUp;
        /// <summary>A fall ended on a block or a ladder, its height in blocks, a step down is a fall of 1 block</summary>
        public event Action<int> Landed;

        private void OnEnable()
        {
            _world.Filled += OnFilled;
        }

        private void Update()
        {
            // Only what Update does is a move -> the animation shows no step when the miner is placed
            Vector2 start = transform.position;
            switch (_motion)
            {
                case Motion.Walking:
                    // W and S go first -> with W and D held the miner climbs to the top of the ladder and only then walks on
                    if (CanStartClimbing())
                    {
                        _motion = Motion.Climbing;
                        TryClimb();
                    }
                    else if (CanLetGo())
                    {
                        StartFalling();
                    }
                    else
                    {
                        WalkSideways();
                    }
                    break;
                case Motion.SteppingUp:
                    StepUp();
                    break;
                case Motion.Climbing:
                    // A and D count only once W and S do not move the miner
                    if (!TryClimb())
                    {
                        ClimbSideways();
                    }
                    break;
                case Motion.Falling:
                    Fall();
                    break;
            }
            _lastMove = (Vector2)transform.position - start;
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

        /// <summary>1 climbs up a ladder, -1 down, 0 stops at once, called every frame like Walk</summary>
        public void Climb(int direction)
        {
            _isClimbPressed = direction != 0 && direction != _climbDirection;
            _climbDirection = direction;
        }

        /// <summary>Places the miner standing in the cell, a fall, a climb or a step-up in progress ends</summary>
        public void WakeUp(Vector2Int cell)
        {
            _row = cell.y;
            _motion = Motion.Walking;
            transform.position = new Vector2(cell.x + 0.5f, _row);
            WokeUp?.Invoke();
        }

        /// <summary>Whether the body reaches into the cell, also beside the column under its middle and between rows</summary>
        public bool Occupies(Vector2Int cell)
        {
            Vector2 feet = transform.position;
            return cell.x >= Mathf.FloorToInt(feet.x - BodyHalfWidth) && cell.x < feet.x + BodyHalfWidth
                && cell.y >= Mathf.FloorToInt(feet.y) && cell.y < feet.y + 2f;
        }

        private void OnFilled()
        {
            // The top row of the world is the surface -> the miner stands in the row above it.
            // The Grid sits at the origin with cells of 1 unit -> the middle of column x is x + 0.5.
            _row = _world.Height;
            transform.position = new Vector2(_spawnColumn + 0.5f, _row);
        }

        // Also between rows on a ladder, the height stays as it is
        private void WalkSideways()
        {
            float y = transform.position.y;
            // Checked before the move, the miner may walk off this block or this ladder
            bool isOnBlock = IsOnBlock();
            float x = transform.position.x + _walkDirection * Mathf.Min(_walkSpeed * Time.deltaTime, MaxDistancePerFrame);
            // Column the front edge of the body walks into
            int column = Mathf.FloorToInt(x + _walkDirection * BodyHalfWidth);
            // Steps up only from a block, not from a ladder -> a ladder has to reach up to the floor beside it
            if (isOnBlock && CanStepUp(column))
            {
                StartSteppingUp(column);
                return;
            }
            if (!Fits(column, y))
            {
                x = FlushAgainst(column);
            }
            // On a ladder the miner goes past the middle of its column only where the whole body fits beside it.
            // Toward a wall the miner then only turns.
            if (!isOnBlock && !Fits(Cell.x + _walkDirection, y))
            {
                x = StopAtMiddle(x);
            }
            transform.position = new Vector2(x, y);
            // The miner walked past an edge or off a ladder, or the floor under the miner was dug
            if (!IsOnBlock() && !IsOnLadder())
            {
                StartFalling();
            }
        }

        // A step is 1 block high and the body rises only with an empty cell above the head.
        // The head rises while still in the column next to the step -> the cell above the head is checked there.
        private bool CanStepUp(int column)
        {
            return !_world.IsEmpty(new Vector2Int(column, _row))
                && Fits(column, _row + 1)
                && _world.IsEmpty(new Vector2Int(column - _walkDirection, _row + 2));
        }

        // Whether the way sideways ends at a wall 2 blocks high or higher, a wall of 1 block is a step
        private bool EndsAtWall(int direction)
        {
            int column = Cell.x + direction;
            // The world edge is a wall -> the search always ends.
            // A hole in the floor does not stop it, it leads only deeper.
            while (Fits(column, _row))
            {
                column += direction;
            }
            return !_world.IsEmpty(new Vector2Int(column, _row + 1));
        }

        // x of the body flush against the column it walks into
        private float FlushAgainst(int column)
        {
            return _walkDirection > 0 ? column - BodyHalfWidth : column + 1 + BodyHalfWidth;
        }

        // x of the body stopped at the middle of its column, a body already past the middle stays where it is
        private float StopAtMiddle(float x)
        {
            float middle = Cell.x + 0.5f;
            float limit = _walkDirection > 0 ? Mathf.Max(middle, transform.position.x) : Mathf.Min(middle, transform.position.x);
            return _walkDirection > 0 ? Mathf.Min(x, limit) : Mathf.Max(x, limit);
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

        // Up with a rung at the feet and room above the head, down onto a rung under the feet
        private bool CanStartClimbing()
        {
            if (_climbDirection > 0)
            {
                return _world.HasLadder(Cell) && _world.IsEmpty(Cell + 2 * Vector2Int.up);
            }
            return _climbDirection < 0 && _world.HasLadder(Cell + Vector2Int.down);
        }

        // S held down the ladder stops at its bottom, a new press of S there lets go.
        // The rung under the feet was checked before -> without a block under them the miner hangs on the last rung.
        private bool CanLetGo()
        {
            return _climbDirection < 0 && _isClimbPressed && !HasFloor();
        }

        // Along the ladder while W or S is held, false when nothing moves the miner
        private bool TryClimb()
        {
            if (_climbDirection == 0)
            {
                return false;
            }
            float y = transform.position.y;
            float distance = Mathf.Min(_climbSpeed * Time.deltaTime, MaxDistancePerFrame);
            float target = _climbDirection > 0 ? ClimbUp(y, distance) : ClimbDown(y, distance);
            if (target == y)
            {
                return false;
            }
            // Into the middle of the column, onto the ladder
            float x = Mathf.MoveTowards(transform.position.x, Cell.x + 0.5f, _walkSpeed * Time.deltaTime);
            transform.position = new Vector2(x, target);
            _row = Mathf.RoundToInt(target);
            return true;
        }

        // Stops at the next row boundary when its row has no rung or a block would be above the head
        private float ClimbUp(float y, float distance)
        {
            int boundary = Mathf.CeilToInt(y);
            var feet = new Vector2Int(Cell.x, boundary);
            // Past the boundary the feet enter its row and the head the row 2 higher
            bool canPass = _world.HasLadder(feet) && _world.IsEmpty(feet + 2 * Vector2Int.up);
            return canPass ? y + distance : Mathf.Min(y + distance, boundary);
        }

        // Stops at the next row boundary when the row under it has no rung
        private float ClimbDown(float y, float distance)
        {
            int boundary = Mathf.FloorToInt(y);
            bool canPass = _world.HasLadder(new Vector2Int(Cell.x, boundary - 1));
            return canPass ? y - distance : Mathf.Max(y - distance, boundary);
        }

        // Between rows A and D go straight sideways where the whole body fits at its height, as to a ladder beside.
        // Into a tunnel the miner first levels with the nearest whole row, at most half a block -> no exact stop needed.
        private void ClimbSideways()
        {
            if (_walkDirection != 0)
            {
                float y = transform.position.y;
                int next = Cell.x + _walkDirection;
                if (!Fits(next, y) && Fits(next, _row))
                {
                    transform.position = new Vector2(transform.position.x, Mathf.MoveTowards(y, _row, _climbSpeed * Time.deltaTime));
                }
                else
                {
                    WalkSideways();
                }
            }
            // In a whole row the miner walks sideways freely, a rung at the feet holds the miner
            if (_motion == Motion.Climbing && transform.position.y == _row)
            {
                _motion = Motion.Walking;
            }
        }

        // Down with no steering in the air, the body only slides fully into the column under its middle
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
                // The falling miner meets the top of a ladder first and catches it there
                if (IsHeld(Cell))
                {
                    _motion = Motion.Walking;
                    transform.position = new Vector2(x, _row);
                    int height = _fallStartRow - _row;
                    Landed?.Invoke(height);
                    HurtByFall(height);
                }
            }
        }

        private void StartFalling()
        {
            // Off a ladder between rows the feet are under the floor of the row above
            _row = Mathf.CeilToInt(transform.position.y);
            _fallStartRow = _row;
            _motion = Motion.Falling;
            _fallSpeed = 0f;
        }

        // Every block above the safe height hurts, a caught ladder ends the fall like a floor
        private void HurtByFall(int height)
        {
            if (height > _safeFallHeight)
            {
                _health.Damage((height - _safeFallHeight) * _fallDamagePerBlock);
            }
        }

        // The body is 2 blocks high, between rows it reaches into 3 of them
        private bool Fits(int column, float y)
        {
            for (int row = Mathf.FloorToInt(y); row < y + 2f; row++)
            {
                if (!_world.IsEmpty(new Vector2Int(column, row)))
                {
                    return false;
                }
            }
            return true;
        }

        // A block under the cell of the feet
        private bool HasFloor()
        {
            return !_world.IsEmpty(Cell + Vector2Int.down);
        }

        // Stands on a block, with the feet between rows on a ladder the miner stands on nothing
        private bool IsOnBlock()
        {
            return transform.position.y == _row && HasFloor();
        }

        // A rung at the feet holds the miner and a rung under them is a floor, a ladder only at the head does neither
        private bool IsOnLadder()
        {
            return _world.HasLadder(Cell) || _world.HasLadder(Cell + Vector2Int.down);
        }

        // A block under the cell, a rung in it or a rung under it holds the feet -> a fall ends in the cell
        private bool IsHeld(Vector2Int cell)
        {
            return !_world.IsEmpty(cell + Vector2Int.down) || _world.HasLadder(cell) || _world.HasLadder(cell + Vector2Int.down);
        }
    }
}
