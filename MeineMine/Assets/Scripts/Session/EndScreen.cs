using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>End screen over the background of the menu: whether the game was won, why it ended, the statistics and Do menu</summary>
    public class EndScreen : MonoBehaviour
    {
        // Scene of the main menu in the Build Profiles
        private const string MenuScene = "MainMenu";
        private const float SecondsPerMinute = 60f;

        [SerializeField] private GameSession _session;
        [SerializeField] private Statistics _statistics;
        [Tooltip("Counts the completed contracts")]
        [SerializeField] private ContractBoard _board;
        [SerializeField] private TMP_Text _title;
        [Tooltip("Sentence on the cause under the title")]
        [SerializeField] private TMP_Text _cause;
        [SerializeField] private StatisticRow _playTimeRow;
        [SerializeField] private StatisticRow _maxDepthRow;
        [SerializeField] private StatisticRow _dugBlocksRow;
        [SerializeField] private StatisticRow _completedRow;
        [SerializeField] private StatisticRow _earnedRow;
        [SerializeField] private StatisticRow _accidentsRow;
        [SerializeField] private Button _menuButton;
        [SerializeField] private string _victoryTitle;
        [SerializeField] private string _defeatTitle;
        [Tooltip("Under the title when all contracts are completed")]
        [SerializeField] private string _allContractsCause;
        [Tooltip("Under the title after a death, giving up too")]
        [SerializeField] private string _noMoneyCause;
        [Tooltip("Under the title when too few diamonds are left for the contracts")]
        [SerializeField] private string _noDiamondsCause;
        [Tooltip("After the whole minutes of the play time")]
        [SerializeField] private string _minutesUnit;

        private void OnEnable()
        {
            _menuButton.onClick.AddListener(LeaveForMenu);
        }

        private void OnDisable()
        {
            _menuButton.onClick.RemoveListener(LeaveForMenu);
        }

        /// <summary>Draws the screen once it is active, only then its texts can be measured</summary>
        public void Show()
        {
            _title.text = _session.Cause == EndCause.AllContracts ? _victoryTitle : _defeatTitle;
            _cause.text = CauseText();
            _playTimeRow.Show($"{Mathf.FloorToInt(_statistics.PlayTime / SecondsPerMinute)} {_minutesUnit}");
            _maxDepthRow.Show(_statistics.MaxDepth.ToString());
            _dugBlocksRow.Show(_statistics.DugBlocks.ToString());
            _completedRow.Show($"{_board.CompletedCount}/{_board.ContractCount}");
            _earnedRow.Show(MoneyText.Of(_statistics.Earned));
            _accidentsRow.Show(_statistics.Accidents.ToString());
        }

        /// <summary>Do menu and Esc, the menu is the only way on from the end (game.md §9)</summary>
        public void LeaveForMenu()
        {
            SceneManager.LoadScene(MenuScene);
        }

        // NoDiamonds is the only cause left for default
        private string CauseText()
        {
            switch (_session.Cause)
            {
                case EndCause.AllContracts:
                    return _allContractsCause;
                case EndCause.NoMoney:
                    return _noMoneyCause;
                default:
                    return _noDiamondsCause;
            }
        }
    }
}
