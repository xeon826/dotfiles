-- Custom autostart (converted from custom/execs.conf)
hl.on("hyprland.start", function()
    hl.exec_cmd("thunderbird", { workspace = "3 silent" })
    hl.exec_cmd("docker-compose -f /home/dan/git_clones/aio/docker-compose.yml up -d")
    hl.exec_cmd("mpDris2")
    hl.exec_cmd("~/.local/bin/helium", { workspace = "2 silent" })
    hl.exec_cmd("pw-loopback --capture-props='media.class=Audio/Sink' --playback-props='node.name=steamlink_sink'")
    hl.exec_cmd("/bin/sh -c 'until systemctl is-active --quiet network-online.target; do sleep 1; done; kitty --title \"weechat\" -e /usr/bin/weechat'",
        { workspace = "3 silent" })
    hl.exec_cmd("flatpak run com.github.iwalton3.jellyfin-mpv-shim")
    hl.exec_cmd("rclone mount gdrive: ~/gdrive-mount --vfs-cache-mode full")
    -- VNC server on the center monitor (wayvnc grabs one output; -o keeps the
    -- pin stable across monitor-mode switches; switch live with `wayvnc ctl`)
    hl.exec_cmd("wayvnc -o DP-3 0.0.0.0 5900")
    hl.exec_cmd("keepassxc ~/Passwords.kdbx --keyfile ~/Documents/keyfile.keyx")
    -- vocalinux intentionally NOT autostarted here: ~/.config/systemd/user/vocalinux.service
    -- is the sole autostart surface. Both racing for the singleton flock made the
    -- systemd unit crash-loop whenever this exec won the race.
end)
