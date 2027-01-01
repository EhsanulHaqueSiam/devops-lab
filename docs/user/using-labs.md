# Use a lab

1. Open **Roadmap** and pick a stage. [All labs](./labs.md) lists the time and RAM each lab needs.
2. Press **Start lab**. The first start creates and provisions the VM, which takes a few minutes. Progress is in the **Logs** tab.
3. Follow the **Guide** tab and work in the **Terminal** tab. The **VS Code** tab opens an editor inside the VM and installs it on first use, which needs internet access.
4. Press **Check my work**. The **Checks** tab shows each check that passed or failed, with a hint for the failures.
5. Press **Stop** when you finish.

## Lab controls

| Button | What it does |
| --- | --- |
| **Start lab** | Creates or boots the VM. The first start also saves a snapshot for resets. |
| **Stop** | Shuts the VM down and keeps your work. |
| **Reset lab** | Restores the starting snapshot. You lose your changes in the VM. |
| **Destroy** | Deletes the VM and frees its disk space. |
| **Check my work** | Runs the lab's checker inside the VM. |

Run one lab at a time if you have less than 8 GB of RAM. The portal warns you when another lab is running.

## Your progress

Progress is saved in `.data/progress.sqlite3` in the repository folder. Accounts are optional and stay in the same file. Delete a VM with **Destroy** and your progress remains.
