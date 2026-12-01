using UnityEngine;

namespace TheLastRoom.Player
{
    [RequireComponent(typeof(CharacterController))]
    [DefaultExecutionOrder(-100)]
    public sealed class PlayerController : MonoBehaviour
    {
        public float walkSpeed = 3.2f;
        public float runSpeed = 5.0f;
        public float mouseSensitivity = 2.0f;
        public float gravity = -18f;

        private CharacterController controller;
        private Transform head;
        private float pitch;
        private float verticalVelocity;
        private bool controlsEnabled = true;

        public Camera Camera { get; private set; }

        public void Configure(Transform headTransform, Camera playerCamera)
        {
            head = headTransform;
            Camera = playerCamera;
        }

        private void Awake()
        {
            controller = GetComponent<CharacterController>();
        }

        private void Start()
        {
            SetControlsEnabled(controlsEnabled);
        }

        public void SetControlsEnabled(bool value)
        {
            controlsEnabled = value;

            if (value)
            {
                Cursor.lockState = CursorLockMode.Locked;
                Cursor.visible = false;
            }
            else
            {
                Cursor.lockState = CursorLockMode.None;
                Cursor.visible = true;
            }
        }

        /// <summary>Batch-mode helper: drops the body at a spot and aims the head by yaw and pitch.</summary>
        public void Teleport(Vector3 position, float yawDegrees, float pitchDegrees)
        {
            if (controller == null)
            {
                return;
            }

            controller.enabled = false;
            transform.position = position;
            transform.rotation = Quaternion.Euler(0f, yawDegrees, 0f);
            controller.enabled = true;

            pitch = Mathf.Clamp(pitchDegrees, -85f, 85f);
            if (head != null)
            {
                head.localRotation = Quaternion.Euler(pitch, 0f, 0f);
            }
        }

        private void Update()
        {
            if (!controlsEnabled || head == null)
            {
                return;
            }

            float lookX = Input.GetAxis("Mouse X") * mouseSensitivity;
            float lookY = Input.GetAxis("Mouse Y") * mouseSensitivity;

            transform.Rotate(0f, lookX, 0f, Space.Self);
            pitch = Mathf.Clamp(pitch - lookY, -85f, 85f);
            head.localRotation = Quaternion.Euler(pitch, 0f, 0f);

            float horizontal = Input.GetAxisRaw("Horizontal");
            float vertical = Input.GetAxisRaw("Vertical");

            Vector3 direction = transform.right * horizontal + transform.forward * vertical;
            if (direction.sqrMagnitude > 1f)
            {
                direction.Normalize();
            }

            float speed = Input.GetKey(KeyCode.LeftShift) ? runSpeed : walkSpeed;

            if (controller.isGrounded && verticalVelocity < 0f)
            {
                verticalVelocity = -2f;
            }

            verticalVelocity += gravity * Time.deltaTime;
            Vector3 motion = direction * speed + Vector3.up * verticalVelocity;
            controller.Move(motion * Time.deltaTime);
        }
    }
}
