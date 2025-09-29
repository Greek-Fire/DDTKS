#version=RHEL9
install
lang en_US.UTF-8
keyboard us
network --bootproto=dhcp --device=link --activate
rootpw --plaintext changeme
firewall --enabled --service=ssh
selinux --enforcing
timezone America/New_York --isUtc
services --enabled=chronyd

repo --name="BaseOS" --baseurl=http://192.168.100.30/kickstart/rhel9/BaseOS
repo --name="AppStream" --baseurl=http://192.168.100.30/kickstart/rhel9/AppStream

bootloader --location=mbr
clearpart --all --initlabel
autopart

%packages
@^minimal-environment
chrony
%end

%post
/usr/bin/systemctl enable sshd
%end
