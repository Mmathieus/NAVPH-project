using UnityEngine;

namespace MeineMine
{
    /// <summary>Rubble of one column that fell in a collapse or a pour, World holds it where it landed already</summary>
    public class RubbleFall
    {
        public RubbleFall(Vector2Int landing, int height, int distance, int highestStart)
        {
            Landing = landing;
            Height = height;
            Distance = distance;
            HighestStart = highestStart;
        }

        /// <summary>The lowest cell it landed in</summary>
        public Vector2Int Landing { get; }
        /// <summary>Cells it landed in, from Landing up</summary>
        public int Height { get; }
        /// <summary>Blocks its lowest piece fell</summary>
        public int Distance { get; }
        /// <summary>Rows from Landing up to the highest one rubble lay in before the fall, no piece shows above it</summary>
        public int HighestStart { get; }
    }
}
