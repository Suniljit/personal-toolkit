export ZSH="$HOME/.oh-my-zsh"
ZSH_THEME=""  # Starship draws the prompt
export PATH="$HOME/.local/bin:$PATH"
export VIRTUAL_ENV_DISABLE_PROMPT=1

# zsh-completions must be on fpath before Oh My Zsh runs compinit
fpath+=${ZSH_CUSTOM:-$ZSH/custom}/plugins/zsh-completions/src

# Order matters: fzf, then fzf-tab, then the two that wrap widgets
plugins=(git uv fzf fzf-tab zsh-autosuggestions zsh-syntax-highlighting)
source $ZSH/oh-my-zsh.sh

alias ls='eza --icons=auto --group-directories-first'
alias ll='eza -lh --icons=auto --group-directories-first --git'
alias la='eza -lah --icons=auto --group-directories-first --git'
alias lt='eza --tree --level=2 --icons=auto'

eval "$(zoxide init zsh)"

# Activate the nearest .venv on cd, deactivate on leaving.
# A .venv committed to git is skipped: activating it would run a stranger's code.
_auto_venv() {
  local d=$PWD
  while [[ $d != / && ! -f $d/.venv/bin/activate ]]; do d=${d:h}; done
  if [[ -f $d/.venv/bin/activate ]] &&
     ! git -C $d ls-files --error-unmatch .venv/bin/activate &>/dev/null; then
    if [[ $VIRTUAL_ENV != $d/.venv ]]; then
      source $d/.venv/bin/activate
      _AUTO_VENV=$VIRTUAL_ENV
    fi
  elif [[ -n $_AUTO_VENV && $VIRTUAL_ENV == $_AUTO_VENV ]]; then
    deactivate
    unset _AUTO_VENV
  fi
}
autoload -Uz add-zsh-hook
add-zsh-hook chpwd _auto_venv
_auto_venv

eval "$(starship init zsh)"
