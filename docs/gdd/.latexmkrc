$pdf_mode = 1;
$out_dir = 'out';

# The editor creates empty subfolders in out/ before each build, remove them when the run ends
END {
    if (opendir(my $dir, $out_dir)) {
        rmdir "$out_dir/$_" for grep { !/^\.\.?$/ } readdir($dir);
        closedir($dir);
    }
}
