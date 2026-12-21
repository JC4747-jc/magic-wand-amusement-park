param([string]$Path)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$images=foreach($scene in 'capture','sample-capture'){
    foreach($tag in 'base2','arc'){
        $dir="$Path/$scene-animation-timeline-capture-arc-20261221-$($scene.Replace('-',''))timeline-$tag"
        Get-ChildItem -LiteralPath $dir -Filter 'pose*.png' |Sort-Object Name
    }
}
if($images.Count -ne 20){throw 'Expected twenty pose frames'}
$b=[Drawing.Bitmap]::new(1280,872)
$g=[Drawing.Graphics]::FromImage($b)
$font=[Drawing.Font]::new('Consolas',10)
try{
 $g.Clear([Drawing.Color]::FromArgb(30,34,40))
 for($i=0;$i -lt 20;$i++){
    $x=256*($i%5);$y=218*[math]::Floor($i/5)
    $im=[Drawing.Image]::FromFile($images[$i].FullName)
    try{
        if($im.Width -ne 640 -or $im.Height -ne 480){throw 'Invalid capture'}
        $g.DrawImage($im,[int]$x,[int]$y,256,192)
        $g.DrawString((("Desktop old","Desktop new","Sample old","Sample new")[[int][Math]::Floor($i/5)]+"  "+$images[$i].BaseName),$font,[Drawing.Brushes]::White,[single]$x,[single]($y+194))
    }finally{$im.Dispose()}
 }
 $b.Save("$PSScriptRoot/flight.png",[Drawing.Imaging.ImageFormat]::Png)
}finally{$font.Dispose();$g.Dispose();$b.Dispose()}
