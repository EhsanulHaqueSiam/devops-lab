# Troubleshooting

Start with the **Pre-flight** page, or run `./scripts/run.sh preflight`. Each failed check says how to fix it.

## The VM does not boot on Windows

Hyper-V, WSL2 and Docker Desktop share the CPU's virtualization support with VirtualBox. VirtualBox 7 runs next to them, but more slowly and sometimes not reliably.

If VMs still fail to boot, turn the Windows hypervisor off. This also stops WSL2 and Docker Desktop. Run this as administrator, then reboot:

```powershell
bcdedit /set hypervisorlaunchtype off
```

To turn it back on, run `bcdedit /set hypervisorlaunchtype auto` and reboot.

## Hardware virtualization is off

Enable Intel VT-x or AMD-V (also called SVM) in your BIOS or UEFI settings.

## The first start is slow

The first start downloads the base box, about 1 GB, and installs the lab's tools. Open the **Logs** tab to see progress. Later starts of the same lab skip both steps.

## Labs do not run on Apple silicon

The lab boxes are x86_64 and VirtualBox on Apple silicon runs only ARM guests. Use an Intel Mac, Linux or Windows machine.

## Report a bug

Use the [bug form](https://github.com/raisulisrahat/devops-lab/issues/new?template=bug_report.yml) and paste the output of the **Logs** tab.
