using UnityEngine;

namespace MeineMine
{
    /// <summary>Plays coins for the reward of a completed contract, purchases and other payments stay silent</summary>
    public class CoinsSound : Sound
    {
        [SerializeField] private ContractBoard _board;
        [SerializeField] private AudioClip _clip;

        private void OnEnable()
        {
            _board.ContractCompleted += OnContractCompleted;
        }

        private void OnDisable()
        {
            _board.ContractCompleted -= OnContractCompleted;
        }

        private void OnContractCompleted()
        {
            Play(_clip);
        }
    }
}
