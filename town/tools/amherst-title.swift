// Original outlined lettering. All geometry is flattened for the portable SVG.
import AppKit
import CoreText
let out = URL(fileURLWithPath:CommandLine.arguments[1])
let w=1400, h=940, scale=2
let cs=CGColorSpace(name:CGColorSpace.sRGB)!
let ctx=CGContext(data:nil,width:w*scale,height:h*scale,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.translateBy(x:0,y:CGFloat(h*scale));ctx.scaleBy(x:CGFloat(scale),y:-CGFloat(scale))
ctx.setLineJoin(.round)
var svg="<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 \(w) \(h)\"><title>GTA Amherst</title>\n"
func shape(_ path:CGPath,_ hex:String,_ line:CGFloat=0,_ x:CGFloat=0,_ y:CGFloat=0){
    var t=CGAffineTransform(translationX:x,y:y)
    let p=path.copy(using:&t)!
    let val = Int(hex,radix:16)!
    let c=CGColor(colorSpace:cs,components:[CGFloat(val>>16)/255,CGFloat(val>>8&255)/255,CGFloat(val&255)/255,1])!
    ctx.addPath(p);ctx.setFillColor(c);ctx.setStrokeColor(c);ctx.setLineWidth(line)
    ctx.drawPath(using:line>0 ? .fillStroke : .fill)
    svg+="<path fill=\"#\(hex)\" stroke=\"#\(hex)\" stroke-linejoin=\"round\" stroke-width=\"\(line)\" d=\""
    p.applyWithBlock{ elem in
        let e=elem.pointee
        func point(_ i:Int)->String{String(format:"%.2f %.2f ",Double(e.points[i].x),Double(e.points[i].y))}
        switch e.type {
        case .moveToPoint: svg+="M"+point(0)
        case .addLineToPoint: svg+="L"+point(0)
        case .addQuadCurveToPoint:svg+="Q"+point(0)+point(1)
        case .addCurveToPoint:svg+="C"+point(0)+point(1)+point(2)
        case .closeSubpath:svg+="Z"
        @unknown default:break
        }
    }
    svg+="\"/>\n"
}
let dark="100E23",cyan="35E6E0",white="FFFEF5",pink="FF3898"
func polygon(_ p:CGMutablePath,_ points:[Int]){
    p.addLines(between:stride(from:0,to:points.count,by:2).map{CGPoint(x:points[$0],y:points[$0+1])});p.closeSubpath()
}
let caps=CGMutablePath()
// Clipped corners, sunken crossbar and an open diagonal cut where the T meets the A.
polygon(caps,[280,103,530,103,580,153,580,249,442,249,442,213,427,198,376,198,361,213,361,451,376,466,442,466,442,383,400,383,400,285,580,285,580,514,534,560,278,560,218,500,218,165])
polygon(caps,[606,103,938,103,902,218,830,218,830,560,689,560,689,218,606,218])
polygon(caps,[965,103,1140,103,1252,560,1103,560,1091,485,1000,485,987,560,845,560])
polygon(caps,[1014,385,1078,385,1048,208])
var tilt=CGAffineTransform(a:1,b:-0.035,c:-0.055,d:1,tx:-9,ty:23)
let g=caps.copy(using:&tilt)!
let script=CGMutablePath()
let font=CTFontCreateWithName("SignPainter-HouseScriptSemibold" as CFString,400,nil)
let line=CTLineCreateWithAttributedString(NSAttributedString(string:"Amherst",attributes:[.font:font]))
for r in CTLineGetGlyphRuns(line) as! [CTRun]{
    for i in 0..<CTRunGetGlyphCount(r){
        var glyph=CGGlyph(), p=CGPoint.zero
        CTRunGetGlyphs(r,CFRangeMake(i,1),&glyph)
        CTRunGetPositions(r,CFRangeMake(i,1),&p)
        if let path=CTFontCreatePathForGlyph(font,glyph,nil){
            script.addPath(path,transform:CGAffineTransform(translationX:p.x,y:p.y))
        }
    }
}
let box=script.boundingBoxOfPath
var slant=CGAffineTransform(translationX:124,y:484).rotated(by:-0.113)
    .scaledBy(x:1155/box.width,y:-326/box.height).translatedBy(x:-box.minX,y:-box.maxY)
let name=script.copy(using:&slant)!
let swash=CGMutablePath()
swash.move(to:CGPoint(x:435,y:811))
swash.addCurve(to:CGPoint(x:1298,y:735),control1:CGPoint(x:735,y:744),control2:CGPoint(x:1204,y:709))
swash.addCurve(to:CGPoint(x:468,y:860),control1:CGPoint(x:1045,y:738),control2:CGPoint(x:675,y:801))
swash.addQuadCurve(to:CGPoint(x:435,y:811),control:CGPoint(x:408,y:862))
swash.closeSubpath()
func star(_ x:CGFloat,_ y:CGFloat,_ r:CGFloat){
    let p=CGMutablePath()
    for i in 0..<4{
        let t=CGAffineTransform(translationX:x,y:y).scaledBy(x:r*0.76,y:r).rotated(by:CGFloat(i)*CGFloat.pi/2+0.12)
        if i==0{p.move(to:CGPoint(x:0,y:-1).applying(t))}
        p.addQuadCurve(to:CGPoint(x:1,y:0).applying(t),control:CGPoint(x:0.07,y:-0.07).applying(t))
    }
    p.closeSubpath()
    shape(p,dark,13);shape(p,white)
}
func save(_ file:String){
    let png=NSBitmapImageRep(cgImage:ctx.makeImage()!).representation(using:.png,properties:[:])!
    try! png.write(to:out.appendingPathComponent(file+".png"))
}
shape(g,dark,62,4,23);shape(g,cyan,28,0,21);shape(g,dark,29)
shape(g,white)
save("GTA")
for path in [swash,name]{shape(path,dark,52,4,12)}
for path in [swash,name]{shape(path,dark,40)}
for path in [swash,name]{shape(path,"8A105E",8,2,8)}
for path in [swash,name]{shape(path,pink,2)}
star(1167,100,68);star(1243,148,32);star(173,529,42)
save("GTA-Amherst")
try! (svg+"</svg>\n").write(to:out.appendingPathComponent("GTA-Amherst.svg"),atomically:true,encoding:.utf8)
