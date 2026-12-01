using UnityEngine;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Sheds dust in the colours of each cracking block of Ceiling from its bottom, more once its group can fall</summary>
    public class DustView : MonoBehaviour
    {
        [SerializeField] private Ceiling _ceiling;
        [Tooltip("Dust falls down to the first block under the cracking one")]
        [SerializeField] private World _world;
        [Tooltip("Rock and grass, their sprites give the colours of the dust")]
        [SerializeField] private Tilemap _blocks;
        [Tooltip("Ore overlays, a grain from a grain of the ore takes its colour")]
        [SerializeField] private Tilemap _ores;
        [SerializeField] private ParticleSystem _dust;
        [Tooltip("Grains per second from one cracking block before its group can fall")]
        [SerializeField] private float _rate = 2f;
        [Tooltip("Times more grains once the group can fall, its cracks grow at the same time")]
        [SerializeField] private float _canFallMultiplier = 1.5f;
        [Tooltip("Blocks per second, the dust falls evenly like a fine powder")]
        [SerializeField] private float _speed = 1.3f;
        [Tooltip("Blocks per second, fastest drift of a grain to either side")]
        [SerializeField] private float _drift = 0.15f;
        [Tooltip("Opacity of a grain from 0 to 1, below 1 it is finer than a chip of the dug block")]
        [SerializeField] private float _opacity = 0.6f;

        private readonly BlockPixels _pixels = new BlockPixels();

        private void Update()
        {
            foreach (CrackingGroup group in _ceiling.CrackingGroups)
            {
                float rate = group.CanFall ? _rate * _canFallMultiplier : _rate;
                foreach (Vector2Int cell in group.Cells)
                {
                    // At most one grain a frame -> the rate stays well under the frame rate
                    if (Random.value < rate * Time.deltaTime)
                    {
                        ShedGrain(cell);
                    }
                }
            }
        }

        // A grain starts under a random pixel of the block, in its colour, and fades out on the floor
        private void ShedGrain(Vector2Int cell)
        {
            // Ceiling works the groups out at its own time in the frame -> a block dug or crushed earlier in it can still be in them
            if (_world.IsEmpty(cell) || !_world.IsEmpty(cell + Vector2Int.down))
            {
                return;
            }
            int fall = 1;
            while (_world.IsEmpty(cell + (fall + 1) * Vector2Int.down))
            {
                fall++;
            }
            Sprite ore = _ores.GetSprite((Vector3Int)cell);
            // Grains cover only a fifth of an ore sprite or less -> every other grain from them on average
            Sprite sprite = ore != null && Random.value < 0.5f ? ore : _blocks.GetSprite((Vector3Int)cell);
            Vector2Int pixel = _pixels.RandomOpaque(sprite);
            Color color = _pixels.ColorOf(sprite, pixel);
            color.a = _opacity;
            var grain = new ParticleSystem.EmitParams
            {
                position = (Vector2)cell + BlockPixels.MiddleOf(pixel).x * Vector2.right,
                velocity = new Vector2(Random.Range(-_drift, _drift), -_speed),
                startLifetime = fall / _speed,
                startColor = color,
            };
            _dust.Emit(grain, 1);
        }
    }
}
