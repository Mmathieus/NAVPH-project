using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.Tilemaps;

namespace MeineMine
{
    /// <summary>Lights the world by whole cells from daylight, the lamp and the torches, an unlit cell shows the darkness block</summary>
    public class LightingView : MonoBehaviour
    {
        // Sky rows of the light texture above the surface, more than the camera ever shows above the miner
        private const int SkyRows = 24;
        private static readonly Vector2Int[] Sides = { Vector2Int.up, Vector2Int.right, Vector2Int.down, Vector2Int.left };

        [SerializeField] private World _world;
        [SerializeField] private MinerMovement _miner;
        [SerializeField] private Upgrades _upgrades;
        [SerializeField] private UpgradeType _lamp;
        [SerializeField] private Torches _torches;
        [Tooltip("Blocks from a torch that is not fading to where full light ends, GDD chapter 4")]
        [SerializeField] private float _torchRadius = 4f;
        [Tooltip("Sprite light at the origin of the grid, every lit sprite is multiplied by its texture")]
        [SerializeField] private Light2D _light;
        [Tooltip("Only darkness, Sprite-Unlit-Default material, its renderer sorts above the miner and under the cursor")]
        [SerializeField] private Tilemap _darkness;
        [SerializeField] private TileBase _darknessTile;
        [Tooltip("Blocks past the radius where the light is dimmed before darkness, GDD chapter 4")]
        [SerializeField] private int _falloffBlocks = 1;
        [Tooltip("Brightness in the falloff, 1 is full light")]
        [SerializeField] private float _falloffBrightness = 0.5f;
        [Tooltip("Brightness by rock blocks the light passed through, the first for none, darkness past the last, GDD chapter 4")]
        [SerializeField] private float[] _brightnessThroughRock = { 1f, 0.55f, 0.3f };
        [Tooltip("Depth in blocks down to which daylight is full, deeper it fades in the steps of light through rock, GDD chapter 4")]
        [SerializeField] private int _fullDaylightDepth = 3;
        [Tooltip("Share of the darkness block over a dim cell for each missing brightness, so the steps join the darkness")]
        [SerializeField] private float _darknessBlend = 0.7f;

        // Indexed [x, y] like World, with the sky rows on top
        private float[,] _brightness;
        // Alpha of the darkness block in each cell of the world, only a change is drawn
        private float[,] _drawnDarkness;
        private Texture2D _texture;
        private Color32[] _pixels;
        // Rock blocks the light passed through before each cell it reached, for the light being added
        private readonly Dictionary<Vector2Int, int> _rockDepths = new Dictionary<Vector2Int, int>();
        // Cells waiting to be searched, one queue for each count of rock blocks
        private Queue<Vector2Int>[] _layers;

        private void Awake()
        {
            _layers = new Queue<Vector2Int>[_brightnessThroughRock.Length];
            for (int depth = 0; depth < _layers.Length; depth++)
            {
                _layers[depth] = new Queue<Vector2Int>();
            }
        }

        private void OnEnable()
        {
            _world.Filled += OnFilled;
        }

        private void LateUpdate()
        {
            for (int x = 0; x < _brightness.GetLength(0); x++)
            {
                for (int y = 0; y < _brightness.GetLength(1); y++)
                {
                    _brightness[x, y] = DaylightAt(new Vector2Int(x, y));
                }
            }
            // The lamp is on the helmet, in the cell above the feet
            AddLight(CenterOf(_miner.Cell + Vector2Int.up), _upgrades.ValueOf(_lamp));
            foreach (Vector2Int torch in _world.TorchCells)
            {
                AddLight(CenterOf(torch), _torchRadius * _torches.RadiusShareOf(torch));
            }
            Draw();
        }

        private void OnDisable()
        {
            _world.Filled -= OnFilled;
        }

        private void OnFilled()
        {
            _brightness = new float[_world.Width, _world.Height + SkyRows];
            _drawnDarkness = new float[_world.Width, _world.Height];
            // Without mipmaps and filtering each pixel stays one sharp cell.
            // An sRGB texture like the sprites -> brightness 0.5 halves their color as in the preview.
            _texture = new Texture2D(_world.Width, _world.Height + SkyRows, TextureFormat.RGBA32, false)
            {
                filterMode = FilterMode.Point,
                wrapMode = TextureWrapMode.Clamp
            };
            _pixels = new Color32[_texture.width * _texture.height];
            // 1 pixel per unit -> 1 pixel per cell, a tight outline would follow the still empty texture -> FullRect
            _light.lightCookieSprite = Sprite.Create(
                _texture,
                new Rect(0, 0, _texture.width, _texture.height),
                Vector2.zero,
                1,
                0,
                SpriteMeshType.FullRect
            );
            for (int x = 0; x < _world.Width; x++)
            {
                for (int y = 0; y < _world.Height; y++)
                {
                    _darkness.SetTile(new Vector3Int(x, y, 0), _darknessTile);
                    _drawnDarkness[x, y] = 1f;
                }
            }
        }

        // Daylight goes through rock, only the depth counts, the sky is a negative depth
        private float DaylightAt(Vector2Int cell)
        {
            int depth = _world.DepthOf(cell);
            if (depth < _fullDaylightDepth)
            {
                return 1f;
            }
            int step = depth - _fullDaylightDepth + 1;
            return step < _brightnessThroughRock.Length ? _brightnessThroughRock[step] : 0f;
        }

        /// <summary>Raises the brightness of every cell the light reaches, by its distance and the rock blocks on the way</summary>
        private void AddLight(Vector2 center, float radius)
        {
            // Search in layers by rock blocks on the way: first every cell reached through dug cells only, then behind 1 block.
            // A cell found again behind fewer blocks moves to the lower layer, its entry in the higher one is skipped.
            _rockDepths.Clear();
            var start = Vector2Int.FloorToInt(center);
            _rockDepths[start] = 0;
            _layers[0].Enqueue(start);
            for (int depth = 0; depth < _layers.Length; depth++)
            {
                while (_layers[depth].Count > 0)
                {
                    Vector2Int cell = _layers[depth].Dequeue();
                    if (_rockDepths[cell] < depth)
                    {
                        continue;
                    }
                    float step = Vector2.Distance(CenterOf(cell), center) <= radius ? 1f : _falloffBrightness;
                    _brightness[cell.x, cell.y] = Mathf.Max(_brightness[cell.x, cell.y], step * _brightnessThroughRock[depth]);
                    // The cell itself does not dim its own light, only the cells behind it
                    int nextDepth = depth + (_world.IsEmpty(cell) ? 0 : 1);
                    if (nextDepth == _layers.Length)
                    {
                        continue;
                    }
                    foreach (Vector2Int side in Sides)
                    {
                        Vector2Int next = cell + side;
                        bool isOnTexture = next.x >= 0 && next.x < _texture.width && next.y >= 0 && next.y < _texture.height;
                        if (!isOnTexture || Vector2.Distance(CenterOf(next), center) > radius + _falloffBlocks)
                        {
                            continue;
                        }
                        if (!_rockDepths.TryGetValue(next, out int known) || nextDepth < known)
                        {
                            _rockDepths[next] = nextDepth;
                            _layers[nextDepth].Enqueue(next);
                        }
                    }
                }
            }
        }

        /// <summary>Brightness into the light texture, the darkness block over each cell whose brightness changed</summary>
        private void Draw()
        {
            for (int x = 0; x < _texture.width; x++)
            {
                for (int y = 0; y < _texture.height; y++)
                {
                    var value = (byte)Mathf.RoundToInt(_brightness[x, y] * 255);
                    _pixels[y * _texture.width + x] = new Color32(value, value, value, 255);
                    // The sky rows have no darkness block
                    if (y >= _world.Height)
                    {
                        continue;
                    }
                    float alpha = _brightness[x, y] > 0 ? (1 - _brightness[x, y]) * _darknessBlend : 1f;
                    if (alpha != _drawnDarkness[x, y])
                    {
                        _darkness.SetColor(new Vector3Int(x, y, 0), new Color(1, 1, 1, alpha));
                        _drawnDarkness[x, y] = alpha;
                    }
                }
            }
            _texture.SetPixels32(_pixels);
            _texture.Apply();
        }

        private static Vector2 CenterOf(Vector2Int cell)
        {
            return cell + new Vector2(0.5f, 0.5f);
        }
    }
}
