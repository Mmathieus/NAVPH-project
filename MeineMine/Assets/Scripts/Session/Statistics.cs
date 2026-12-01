using UnityEngine;

namespace MeineMine
{
    /// <summary>Gathers the statistics of the end screen while the game runs, the contracts are counted by the board</summary>
    public class Statistics : MonoBehaviour
    {
        [SerializeField] private MinerMovement _movement;
        [SerializeField] private MinerDigging _digging;
        [SerializeField] private Wallet _wallet;
        [SerializeField] private Health _health;

        private float _playTime;
        private int _maxDepth;
        private int _dugBlocks;
        private int _earned;
        private int _accidents;
        // Money after its last change, a rise from it is earned
        private int _money;

        /// <summary>Seconds the game ran, a screen, a window or a blackout stops it</summary>
        public float PlayTime => _playTime;
        public int MaxDepth => _maxDepth;
        public int DugBlocks => _dugBlocks;
        /// <summary>Rewards of the completed contracts, the money at the start is not earned</summary>
        public int Earned => _earned;
        public int Accidents => _accidents;

        private void OnEnable()
        {
            _digging.BlockDug += OnBlockDug;
            _wallet.MoneyChanged += OnMoneyChanged;
            _health.AccidentHappened += OnAccidentHappened;
        }

        // The wallet gets its money at the start in Awake
        private void Start()
        {
            _money = _wallet.Money;
        }

        // On scaled time -> the time stands with the game.
        // The miner announces no movement -> the depth is read after it has moved, as in DepthView.
        private void LateUpdate()
        {
            _playTime += Time.deltaTime;
            _maxDepth = Mathf.Max(_maxDepth, _movement.Depth);
        }

        private void OnDisable()
        {
            _digging.BlockDug -= OnBlockDug;
            _wallet.MoneyChanged -= OnMoneyChanged;
            _health.AccidentHappened -= OnAccidentHappened;
        }

        private void OnBlockDug(Vector2Int cell, BlockType block)
        {
            _dugBlocks++;
        }

        // Only a completed contract adds money -> every rise is earned, a payment only lowers it
        private void OnMoneyChanged()
        {
            _earned += Mathf.Max(0, _wallet.Money - _money);
            _money = _wallet.Money;
        }

        private void OnAccidentHappened()
        {
            _accidents++;
        }
    }
}
