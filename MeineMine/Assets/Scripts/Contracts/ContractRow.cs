using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows one offered contract on the board screen with its reward and the button that completes it</summary>
    public class ContractRow : MonoBehaviour
    {
        [SerializeField] private ContractBoard _board;
        [SerializeField] private Warehouse _warehouse;
        [Tooltip("Items and highlight of the contract, drawn as in the contract panel")]
        [SerializeField] private ContractSlot _slot;
        [Tooltip("Reward, for example 235")]
        [SerializeField] private TMP_Text _reward;
        [Tooltip("Odovzdať, disabled while the warehouse lacks pieces")]
        [SerializeField] private Button _completeButton;

        // The contract shown in the row, the button completes it
        private Contract _contract;

        private void OnEnable()
        {
            _completeButton.onClick.AddListener(OnCompleteClicked);
        }

        private void OnDisable()
        {
            _completeButton.onClick.RemoveListener(OnCompleteClicked);
        }

        public void Show(Contract contract)
        {
            gameObject.SetActive(true);
            _contract = contract;
            bool canComplete = _board.CanComplete(contract);
            _slot.Show(contract, _warehouse, canComplete);
            _reward.text = contract.Reward.ToString();
            _completeButton.interactable = canComplete;
        }

        public void Hide()
        {
            gameObject.SetActive(false);
        }

        // A disabled button cannot be clicked -> the warehouse holds every piece of the contract
        private void OnCompleteClicked()
        {
            _board.Complete(_contract);
        }
    }
}
