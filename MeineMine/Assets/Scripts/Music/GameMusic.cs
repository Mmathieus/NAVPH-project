using UnityEngine;

namespace MeineMine
{
    /// <summary>Tells the music player what happens in the game: the miner in the mine, a blackout, the end of the game</summary>
    public class GameMusic : MonoBehaviour
    {
        [Tooltip("The mine begins where its daylight ends")]
        [SerializeField] private LightingView _lighting;
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private Blackout _blackout;
        [SerializeField] private GameSession _session;

        private MusicPlayer _player;

        private void OnEnable()
        {
            _session.GameEnded += OnGameEnded;
        }

        private void Start()
        {
            _player = MusicPlayer.Instance;
        }

        private void Update()
        {
            _player.IsInMine = !_lighting.HasDaylight(_movement.Cell);
            _player.Darkness = _blackout.Darkness;
        }

        private void OnDisable()
        {
            _session.GameEnded -= OnGameEnded;
        }

        // The blackout starts now too -> the tracks change in its dark
        private void OnGameEnded()
        {
            _player.PlayMenu();
        }
    }
}
