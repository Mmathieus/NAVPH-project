using UnityEngine;

namespace MeineMine
{
    /// <summary>Now and then sends a flock of birds across the view, each bird beats its wings a while, then glides</summary>
    public class Flock : MonoBehaviour
    {
        // Seconds of one cycle of the wing beat: flapping, then gliding
        private const float BeatCycle = 2.2f;
        // Share of the cycle spent flapping
        private const float FlapShare = 0.6f;
        // Frames per second while flapping
        private const float FlapRate = 9f;
        // Blocks, 1.5 px up and down
        private const float BobHeight = 1.5f / 16f;
        // Radians per second of the bobbing
        private const float BobSpeed = 2.2f;
        // Wings level, the bird also glides on it
        private const int GlideFrame = 1;
        // One flap: wings up, level, down, level
        private static readonly int[] FlapFrames = { 0, 1, 2, 1 };

        [SerializeField] private CameraFollow _camera;
        [Tooltip("Birds, the leader first, their places in the scene give the shape of the flock flying left")]
        [SerializeField] private SpriteRenderer[] _birds;
        [Tooltip("Frames of the wing beat: wings up, level, down")]
        [SerializeField] private Sprite[] _frames;
        [Tooltip("Fewest birds in a flight, the most are all of them")]
        [SerializeField] private int _minCount = 3;
        [Tooltip("Seconds, shortest wait for the next flight")]
        [SerializeField] private float _minWait = 10f;
        [Tooltip("Seconds, longest wait for the next flight")]
        [SerializeField] private float _maxWait = 20f;
        [Tooltip("Blocks per second")]
        [SerializeField] private float _speed = 3.75f;
        [Tooltip("Blocks, the flock flies at most this much higher or lower than its place in the scene")]
        [SerializeField] private float _heightVariation = 1f;
        [Tooltip("Blocks from the camera to where the flock appears and disappears, beyond the edge of the view")]
        [SerializeField] private float _edgeDistance = 24f;
        [Tooltip("Share of the camera movement by which the flock passes on the screen, the world passes by all of it")]
        [Range(0f, 1f)]
        [SerializeField] private float _scroll = 0.5f;

        // Place of each bird in the flock, bobbing moves it up and down from there
        private Vector3[] _offsets;
        // From 0 to 1, birds of the flock do not beat their wings in step
        private float[] _phases;
        // Height of the flock in the scene, flights vary around it
        private float _baseY;
        // Seconds to the next flight
        private float _waitLeft;
        private bool _isFlying;
        // 1 to the right, -1 to the left
        private int _direction;
        // Blocks, place of the flock in its layer, the layer follows the camera by 1 - _scroll of its movement
        private float _place;

        private void Awake()
        {
            _offsets = new Vector3[_birds.Length];
            _phases = new float[_birds.Length];
            for (int i = 0; i < _birds.Length; i++)
            {
                _offsets[i] = _birds[i].transform.localPosition;
                _phases[i] = Random.value;
                _birds[i].enabled = false;
            }
            _baseY = transform.position.y;
            _waitLeft = Random.Range(_minWait, _maxWait);
        }

        private void OnEnable()
        {
            _camera.Moved += OnMoved;
        }

        private void OnDisable()
        {
            _camera.Moved -= OnMoved;
        }

        // Moved comes every frame -> the flock moves after the camera like the clouds.
        // Unscaled time like the clouds -> birds fly on behind an open screen too.
        private void OnMoved()
        {
            if (_isFlying)
            {
                Fly();
                return;
            }
            _waitLeft -= Time.unscaledDeltaTime;
            if (_waitLeft <= 0f)
            {
                StartFlight();
            }
        }

        private void StartFlight()
        {
            _isFlying = true;
            _direction = Random.value < 0.5f ? 1 : -1;
            // Behind the edge of the view on the side the flock comes from
            _place = _camera.transform.position.x * _scroll - _direction * _edgeDistance;
            transform.position = new Vector3(
                transform.position.x,
                _baseY + Random.Range(-_heightVariation, _heightVariation),
                transform.position.z
            );
            // The flock in the scene flies left, flipped it flies right with the leader in front
            transform.localScale = new Vector3(-_direction, 1f, 1f);
            int count = Random.Range(_minCount, _birds.Length + 1);
            for (int i = 0; i < _birds.Length; i++)
            {
                _birds[i].enabled = i < count;
            }
        }

        private void Fly()
        {
            _place += _direction * _speed * Time.unscaledDeltaTime;
            float cameraX = _camera.transform.position.x;
            float x = cameraX * (1f - _scroll) + _place;
            transform.position = new Vector3(x, transform.position.y, transform.position.z);
            for (int i = 0; i < _birds.Length; i++)
            {
                // Where the bird is in its cycle, from 0 to 1, it flaps at the start and glides for the rest
                float beat = Mathf.Repeat(Time.unscaledTime / BeatCycle + _phases[i], 1f);
                int flap = (int)(Time.unscaledTime * FlapRate + _phases[i] * FlapFrames.Length) % FlapFrames.Length;
                _birds[i].sprite = _frames[beat < FlapShare ? FlapFrames[flap] : GlideFrame];
                float bob = BobHeight * Mathf.Sin(Time.unscaledTime * BobSpeed + _phases[i] * 2f * Mathf.PI);
                _birds[i].transform.localPosition = _offsets[i] + Vector3.up * bob;
            }
            // Past the edge on the far side, or left behind when the camera moves away faster than the flock flies
            if (Mathf.Abs(x - cameraX) > _edgeDistance)
            {
                EndFlight();
            }
        }

        private void EndFlight()
        {
            _isFlying = false;
            foreach (SpriteRenderer bird in _birds)
            {
                bird.enabled = false;
            }
            _waitLeft = Random.Range(_minWait, _maxWait);
        }
    }
}
