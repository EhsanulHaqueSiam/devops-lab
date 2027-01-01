# Use a lab

1. Open **Roadmap**. Choose **Preview** for the suggested lab or **All 11 stages** to browse the course. The preview lists tools, estimated time and hardware requirements. Press `/` to search the library.
2. Choose **Open lab** to read the guide. Press **Start lab** to boot the VM. The first boot can take a few minutes. Follow its progress in **VM logs**.
3. Follow the **Guide** and run commands in **Terminal**. Select a component in the diagram to see what it does.
4. Press **Check my work**. **Checks** shows each result and a hint for failures. The Compose diagram marks the last failed connection until you check again.
5. Press **Stop** when you finish. Choose **Resume lab** on the roadmap to return to unfinished work.

Press **Shift+Esc** to move focus out of the terminal. To edit files in the VM, open **VS Code**. The first use requires internet access.

## Practice without a VM

Choose **Practice without a VM** on the roadmap to open the Docker Compose exercise. Select a service to see how nginx forwards requests to the Python API and how the API uses Redis. Edit the three settings and press **Check settings**. This exercise runs in your browser and leaves the VM, attempt count and XP unchanged.

## Lab controls

| Button | What it does |
| --- | --- |
| **Start lab** | Creates or boots the VM. The first start also saves a snapshot for resets. |
| **Stop** | Shuts the VM down and keeps your work. |
| **Reset lab** | Restores the starting snapshot. You lose your changes in the VM. |
| **Destroy** | Deletes the VM and frees its disk space. |
| **Check my work** | Runs the lab's checker inside the VM. |

Open **More VM actions** to find **Reset lab** and **Destroy**. Run one lab at a time if you have less than 8 GB of RAM. The portal warns you when another lab is running.

## Your progress

Log in before you start a lab to keep your own progress. Signed-out learners and the command line share one guest history. All accounts share the same VMs. Resetting a VM affects everyone using it.

The controller saves progress and local accounts in `.data/progress.sqlite3`. Destroying a VM leaves your progress intact. A failed start or a checker error does not count as an attempt. A completed check counts as an attempt even when some tasks fail. Once you pass, later checks can update feedback without taking away XP.

When you upgrade from shared progress, the controller copies the previous lab and topic history to the guest profile and keeps the original tables. Set your role and bio again after signing in. The old database stored only total attempts, so it cannot recover a first-try bonus lost to a later check.
