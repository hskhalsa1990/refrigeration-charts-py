#!/usr/bin/perl
# Perl (core modules only): dome.json -> isometric SVG.  perl perl_dome_svg.pl dome.json dome.svg
# Author: H. S. Khalsa
use strict; use warnings; use JSON::PP; use List::Util qw(min max);
my ($in, $out) = @ARGV; die "usage: $0 dome.json dome.svg\n" unless $out;
open my $fh, '<', $in or die $!; my $d = decode_json(do { local $/; <$fh> }); close $fh;
my @all = (@{$d->{liquid}}, @{$d->{vapour}});
my (@lo, @hi); for my $i (0..2) { $lo[$i] = min(map { $_->[$i] } @all); $hi[$i] = max(map { $_->[$i] } @all); }
sub proj { my ($p) = @_; my @n = map { ($p->[$_] - $lo[$_]) / (($hi[$_] - $lo[$_]) || 1) } 0..2; my $a = atan2(1,1)*4/6;
  return sprintf("%.1f,%.1f", 450 + 300*($n[0]-$n[1])*cos($a), 480 - 300*(($n[0]+$n[1])*sin($a) + $n[2]*1.1)); }
sub line { my ($pts, $c) = @_; return qq(<polyline fill="none" stroke="$c" stroke-width="2" points=") . join(" ", map { proj($_) } @$pts) . qq("/>); }
my $body = line($d->{liquid}, "#1f77b4") . line($d->{vapour}, "#d62728");
open my $o, '>', $out or die $!;
print $o qq(<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600"><text x="20" y="30" font-family="sans-serif">$d->{fluid}</text>$body</svg>);
close $o; print "wrote $out\n";
