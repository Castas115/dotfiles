function y --description 'yazi, resuming at and persisting last visited dir'
    set state_dir ~/.local/state/yazi
    mkdir -p $state_dir
    set cwd_file $state_dir/cwd

    set start_dir $PWD
    if test (count $argv) -eq 0; and test -f $cwd_file
        set start_dir (cat $cwd_file)
    end

    yazi $start_dir --cwd-file="$cwd_file"

    if test -f $cwd_file
        set cwd (cat $cwd_file)
        if test -n "$cwd"; and test "$cwd" != "$PWD"
            builtin cd -- "$cwd"
        end
    end
end
