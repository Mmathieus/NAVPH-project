using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Draws a crack over the block being dug, it grows at every hit by how far the digging got</summary>
    public class DigCrackView : MonoBehaviour
    {
        [Tooltip("Its progress picks the stage, the crack goes when the digging stops or the block is dug")]
        [SerializeField] private MinerDigging _digging;
        [Tooltip("Its Hit grows the crack, the hit that digs the block out is BlockDug")]
        [SerializeField] private MinerAnimation _animation;
        [Tooltip("Only dig cracks, a cracking ceiling block keeps its own crack on Cracks while it is dug")]
        [SerializeField] private Tilemap _digCracks;
        [Tooltip("DigCrackFirstStage to DigCrackFourthStage, each quarter of the digging draws the next")]
        [SerializeField] private TileBase[] _stages;

        // Progress of the block being dug from 0 to 1, Hit comes later in the same frame
        private float _progress;

        private void OnEnable()
        {
            _digging.DigProgressed += OnDigProgressed;
            _digging.BlockDug += OnBlockDug;
            _animation.Hit += OnHit;
        }

        private void OnDisable()
        {
            _digging.DigProgressed -= OnDigProgressed;
            _digging.BlockDug -= OnBlockDug;
            _animation.Hit -= OnHit;
        }

        private void OnDigProgressed(Vector2Int cell, float progress)
        {
            _progress = progress;
            // The digging stopped before the block was dug, its progress is lost (GDD 3.1) -> so is its crack
            if (progress == 0f)
            {
                _digCracks.SetTile((Vector3Int)cell, null);
            }
        }

        private void OnBlockDug(Vector2Int cell, BlockType block)
        {
            _digCracks.SetTile((Vector3Int)cell, null);
        }

        // The crack grows with the debris of the hit, never while the pickaxe is in the air.
        // The progress is below 1 at a hit, the hit that digs the block out is BlockDug.
        private void OnHit(Vector2Int cell)
        {
            _digCracks.SetTile((Vector3Int)cell, _stages[(int)(_progress * _stages.Length)]);
        }
    }
}
