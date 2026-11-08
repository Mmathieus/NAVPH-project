using UnityEngine;

namespace MeineMine
{
    /// <summary>Walks the miner sideways through the empty cells of World, the feet always on the floor of a row</summary>
    public class MinerMovement : MonoBehaviour
    {
        // Blocks, the trunk of the sprite is 12 px wide -> the miner fits into a shaft 1 block wide
        private const float BodyHalfWidth = 0.375f;
        // Blocks, under 1 block a frame the body cannot skip a wall 1 block thick even when a frame lags
        private const float MaxDistancePerFrame = 0.9f;

        [SerializeField] private World _world;
        [Tooltip("Blocks per second")]
        [SerializeField] private float _walkSpeed = 5f;
        [Tooltip("Column where the miner starts on the surface, in front of the warehouse")]
        [SerializeField] private int _spawnColumn = 60;

        // Row of the feet, the body takes it and the row above
        private int _row;
        // -1 left, 0 none, 1 right
        private int _walkDirection;

        private void OnEnable()
        {
            _world.Filled += OnFilled;
        }

        private void Update()
        {
            float x = transform.position.x + _walkDirection * Mathf.Min(_walkSpeed * Time.deltaTime, MaxDistancePerFrame);
            // Column the front edge of the body walks into
            int column = Mathf.FloorToInt(x + _walkDirection * BodyHalfWidth);
            if (!CanStand(new Vector2Int(column, _row)))
            {
                // Flush against the wall
                x = _walkDirection > 0 ? column - BodyHalfWidth : column + 1 + BodyHalfWidth;
            }
            transform.position = new Vector2(x, _row);
        }

        private void OnDisable()
        {
            _world.Filled -= OnFilled;
        }

        /// <summary>-1 walks left, 1 right, 0 stops at once</summary>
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

        // The body is 2 blocks high
        private bool CanStand(Vector2Int cell)
        {
            return _world.IsEmpty(cell) && _world.IsEmpty(cell + Vector2Int.up);
        }
    }
}
