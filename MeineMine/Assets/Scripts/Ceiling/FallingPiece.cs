using UnityEngine;

namespace MeineMine
{
    /// <summary>One piece of rubble falling into the cell World holds it in already, for RubbleFallView and the injury in Ceiling</summary>
    public class FallingPiece
    {
        // Blocks per second
        private float _speed;
        // Seconds to the start of the fall, below 0 how long ago it started
        private float _delay;

        public FallingPiece(int highestRow, float delay)
        {
            HighestRow = highestRow;
            _delay = delay;
        }

        /// <summary>Highest row rubble lay in before the fall, the piece never shows above it</summary>
        public int HighestRow { get; }
        /// <summary>Blocks the piece still is above the cell it lands in</summary>
        public float Remaining { get; private set; }

        /// <summary>The cell the piece lands in is lower by the blocks, a piece already falling keeps its speed</summary>
        public void Lower(int blocks)
        {
            Remaining += blocks;
        }

        public void Fall(float seconds, float acceleration, float maxSpeed)
        {
            _delay -= seconds;
            // Only the part of the frame after the delay ran out
            float falling = Mathf.Clamp(-_delay, 0f, seconds);
            _speed = Mathf.Min(_speed + acceleration * falling, maxSpeed);
            Remaining = Mathf.Max(Remaining - _speed * falling, 0f);
        }
    }
}
