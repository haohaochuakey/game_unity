using System;

namespace TheLastRoom.Interaction
{
    public sealed class DoorInteractable : InteractableBase
    {
        public event Action Touched;

        private void Awake()
        {
            SetPrompt("Cửa đã khóa");
        }

        public void SetOpen(bool open)
        {
            SetPrompt(open ? "Bước qua cửa" : "Cửa đã khóa");
        }

        protected override void OnInteract()
        {
            Touched?.Invoke();
        }
    }
}
