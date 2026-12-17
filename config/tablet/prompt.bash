# Source from interactive Bash. Keep PS1 and any existing prompt hooks.
[[ $- == *i* && ${TERM-} == linux && -z ${SSH_TTY-} && -t 1 ]] || return 0

# Keep pending input intact and return to it when the menu closes.
bind -x '"\e[91~":/usr/local/bin/surco wifi menu'
bind -x '"\e[92~":/usr/local/bin/surco bt menu'

_surco_draw_prompt() {
    local cols=${COLUMNS:-0} rows=${LINES:-0} row=1
    local bat=' --' bc=33 wifi='?' wc=33 bt=○ hc=31 touch='?' tc=33 rot=' -- ' rc=33
    local raw value ignored radio
    [[ -z ${NO_COLOR-} && $cols =~ ^[0-9]+$ && $rows =~ ^[0-9]+$ ]] || return 0
    (( cols > 53 && rows > 1 )) || return 0
    case ${SURCO_PANEL:-up} in
        up) ;;
        down) row=$rows ;;
        *) return 0 ;;
    esac
    if IFS= read -r raw 2>/dev/null </run/phj-battery/status &&
       [[ $raw =~ ^Batería[[:space:]]([0-9]{1,3})% ]]; then
        value=$((10#${BASH_REMATCH[1]}))
        if (( value <= 100 )); then
            printf -v bat '%3d' "$value"
            (( value > 30 )) && bc=32
            (( value <= 15 )) && bc=31
        fi
    fi
    if read -r value 2>/dev/null </sys/class/net/wlan0/operstate; then
        case $value in
            up) wifi=• wc=32 ;;
            down|dormant) wifi=○ wc=31 ;;
        esac
    fi
    for radio in /sys/class/bluetooth/hci[0-9]*; do
        if [[ -d $radio ]]; then bt=• hc=32; break; fi
    done
    if read -r value 2>/dev/null </sys/bus/spi/drivers/surco_touch/spi0.0/touch_enabled; then
        case $value in
            1) touch=• tc=32 ;;
            0) touch=○ tc=31 ;;
        esac
    fi
    if read -r ignored value 2>/dev/null </run/phj-rotate/state; then
        case $value in
            auto) rot=AUTO rc=36 ;;
            bloqueada) rot=LOCK ;;
        esac
    fi
    printf '\0337\033[%d;%dH\033[1;36mSURCO\033[0m | BAT \033[1;%dm%s%%\033[0m | WIFI \033[1;%dm%s\033[0m | BT \033[1;%dm%s\033[0m | TOUCH \033[1;%dm%s\033[0m | ROT \033[1;%dm%s\033[0m\0338' \
        "$row" "$((cols-53))" "$bc" "$bat" "$wc" "$wifi" "$hc" "$bt" "$tc" "$touch" "$rc" "$rot"
}
for _surco_hook in "${PROMPT_COMMAND[@]}"; do
    if [[ $_surco_hook == _surco_draw_prompt ]]; then
        unset _surco_hook
        return 0
    fi
done
unset _surco_hook
PROMPT_COMMAND+=(_surco_draw_prompt)
