using System;

namespace TheLastRoom.Interaction
{
    public sealed class NoteInteractable : InteractableBase
    {
        public event Action Interacted;

        private void Awake()
        {
            SetPrompt("Đọc biên bản");
        }

        protected override void OnInteract()
        {
            Interacted?.Invoke();
        }
    }
}
