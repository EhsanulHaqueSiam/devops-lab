# Troubleshooting

Open **System check** from the navigation menu, or run `./scripts/run.sh preflight`. Each failed check says how to fix it.

## The VM does not boot on Windows

Hyper-V, WSL2 and Docker Desktop share the CPU's virtualization support with VirtualBox. When they run together, VirtualBox 7 can slow down or fail to start a VM.

If the VM still fails to boot, you can turn off the Windows hypervisor. **This also stops WSL2 and Docker Desktop.** Run this command as an administrator, then reboot:

```powershell
bcdedit /set hypervisorlaunchtype off
```

To turn it back on, run `bcdedit /set hypervisorlaunchtype auto` and reboot.

## Hardware virtualization is off

Enable Intel VT-x or AMD-V (also called SVM) in your BIOS or UEFI settings.

## The first start is slow

The first start installs the lab's tools. If you skipped the base box download, Vagrant also downloads about 1 GB. Open the **VM logs** tab to see progress. Later starts of the same lab skip both steps.

## Labs do not run on Apple silicon

The lab boxes are x86_64 and VirtualBox on Apple silicon runs only ARM guests. Run the VM on an Intel Mac or an x86_64 Linux or Windows computer. You can still [use the portal without a VM](./install.md#start-the-portal-without-a-vm).

## Report a bug

Use the [bug form](https://github.com/raisulisrahat/devops-lab/issues/new?template=bug_report.yml) and include the relevant lines from **VM logs**. Remove secrets before you submit the report.
