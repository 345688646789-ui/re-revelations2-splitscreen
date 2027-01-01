
.text
.balign 16
.globl hud_entry
hud_entry:
.Lhud_entry:
    sub sp,sp,#0xd0
    stp q0,q1,[sp,#0]
    stp q2,q3,[sp,#32]
    stp q4,q5,[sp,#64]
    stp q6,q7,[sp,#96]
    stp x9,x10,[sp,#0x80]
    stp x11,x12,[sp,#0x90]
    stp x13,x14,[sp,#0xa0]
    stp x15,x16,[sp,#0xb0]
    str x17,[sp,#0xc0]
    mrs x17,nzcv
    str x17,[sp,#0xc8]
    adr x9,.Lhud_entry
    movz x10,#0x0770
    movk x10,#0xf9,lsl #16
    sub x9,x9,x10
    movz x10,#0xb9a0
    movk x10,#0x1e6,lsl #16
    ldr w11,[x9,x10]
    cmp w11,#1
    b.eq check_view
    cmp w11,#2
    b.ne hud_exit
check_view:
    cmp w26,#64
    b.lt hud_exit
    cmp w27,#64
    b.lt hud_exit
    cmp w26,#2,lsl #12
    b.gt hud_exit
    cmp w27,#2,lsl #12
    b.gt hud_exit
    movz x10,#0x0780
    movk x10,#0x1e3,lsl #16
    ldr x10,[x9,x10]
    cbz x10,hud_exit
    ldr x10,[x10]
    cbz x10,hud_exit
    ldr w12,[x10,#0xd9c]
    cmp w12,#2
    b.ne hud_exit
class_check:
    ldr x11,[x20]
    sub x11,x11,x9
    lsr x14,x11,#32
    cbnz x14,hud_exit
    adr x12,class_table
class_loop:
    ldr w13,[x12],#4
    cbz w13,hud_exit
    and w14,w13,#0x1fffffff
    cmp w11,w14
    b.ne class_loop
    lsr w13,w13,#29
    cbz w13,hud_exit
    fcmp s8,#0.0
    b.le hud_exit
    fcmp s9,#0.0
    b.le hud_exit
    ldp s4,s5,[x20,#0x70]
    fcmp s4,#0.0
    b.le hud_exit
    fcmp s5,#0.0
    b.le hud_exit
    cmp w13,#6
    b.hs owner_target
    add x11,x21,#0x144
    ldp x12,x14,[x11]
    add x15,x10,#0x68
    ldp x16,x17,[x15]
    cmp x12,x16
    b.ne generic_second
    cmp x14,x17
    b.eq generic_dimensions
generic_second:
    add x15,x10,#0x208
    ldp x16,x17,[x15]
    cmp x12,x16
    b.ne hud_exit
    cmp x14,x17
    b.ne hud_exit
generic_dimensions:
    scvtf s0,w27
    scvtf s1,w26
    mov w14,#800
    scvtf s2,w14
    mov w14,#360
    scvtf s3,w14
    fdiv s6,s0,s2
    fdiv s7,s1,s3
    cmp w13,#2
    b.eq stretched
    fmin s6,s6,s7
    fmov s7,s6
stretched:
    // Canvas pixel margins. Fit for HUD, fill for fades.
    fmsub s2,s2,s6,s0
    fmsub s3,s3,s7,s1
    fmov s0,#0.5
    cmp w13,#4
    b.eq left
    cmp w13,#3
    b.eq right
    cmp w13,#5
    b.eq right
    fmul s2,s2,s0
    b right
left:
    fmov s2,wzr
right:
    cmp w13,#5
    b.eq bottom
    fmul s3,s3,s0
    b bottom

owner_target:
    // The game reads the resource/profile owner from the native GUI object's +0x330.
    // Only 0/1 is eligible. A draw must already contain the owner's actual pane;
    // never paint another per-player viewport blindly.
    ldr w14,[x20,#0x330]
    cmp w14,#1
    b.hi hud_exit
    add x12,x10,#0x68
    cbz w14,owner_rect
    add x12,x10,#0x208
owner_rect:
    ldp w14,w15,[x12]
    ldp w16,w17,[x12,#8]
    add x9,x21,#0x144
    ldp w9,w10,[x9]
    add x11,x21,#0x14c
    ldp w11,w12,[x11]
    cmp w14,w9
    b.lt hud_exit
    cmp w15,w10
    b.lt hud_exit
    cmp w16,w11
    b.gt hud_exit
    cmp w17,w12
    b.gt hud_exit
    sub w16,w16,w14
    sub w17,w17,w15
    sub w14,w14,w9
    sub w15,w15,w10
    cmp w16,#64
    b.lt hud_exit
    cmp w17,#64
    b.lt hud_exit
    // Native draw uses layout+0x80/+0x84 for source width/height.
    // Unlike the previous assumed 800x360 layout, use the actual authored canvas.
    ldr x12,[x20,#0x100]
    cbz x12,hud_exit
    ldp w9,w10,[x12,#0x80]
    cmp w9,#64
    b.lt hud_exit
    cmp w10,#64
    b.lt hud_exit
    cmp w9,#2,lsl #12
    b.gt hud_exit
    cmp w10,#2,lsl #12
    b.gt hud_exit
    scvtf s0,w16
    scvtf s1,w17
    scvtf s2,w9
    scvtf s3,w10
    fdiv s6,s0,s2
    fdiv s7,s1,s3
    fmin s6,s6,s7
    fmov s7,s6
    fmsub s2,s2,s6,s0
    fmsub s3,s3,s7,s1
    cmp w13,#7
    b.ne owner_add_origin
    // Reticle: centre its authored canvas in its owner's pane.
    // Keep native animation and translation, no modification to shooting.
    fmov s0,#0.5
    fmul s2,s2,s0
    fmul s3,s3,s0
owner_add_origin:
    scvtf s0,w14
    scvtf s1,w15
    fadd s2,s2,s0
    fadd s3,s3,s1
bottom:
    // Preserve native object scaling and offsets, mapped to the new canvas.
    fmul s4,s4,s6
    fmul s5,s5,s7
    fdiv s6,s4,s9
    fdiv s7,s5,s8
    fmov s0,w23
    fmov s1,w24
    fmadd s2,s0,s6,s2
    fmadd s3,s1,s7,s3
    // Synchronize shader constants and the GUI context's later scissor transform.
    fmov w23,s2
    fmov w24,s3
    fmov s9,s4
    fmov s8,s5
    scvtf s0,w27
    scvtf s1,w26
    fmov s6,#2.0
    fdiv s0,s6,s0
    fdiv s1,s6,s1
    fneg s1,s1
    fmul s4,s4,s0
    fmul s5,s5,s1
    fmov s6,#-1.0
    fmadd s2,s2,s0,s6
    fmov s6,#1.0
    fmadd s3,s3,s1,s6
    stp s4,s5,[x8]
    stp s2,s3,[x8,#8]
hud_exit:
    ldr x17,[sp,#0xc8]
    msr nzcv,x17
    ldr x17,[sp,#0xc0]
    ldp x15,x16,[sp,#0xb0]
    ldp x13,x14,[sp,#0xa0]
    ldp x11,x12,[sp,#0x90]
    ldp x9,x10,[sp,#0x80]
    ldp q6,q7,[sp,#96]
    ldp q4,q5,[sp,#64]
    ldp q2,q3,[sp,#32]
    ldp q0,q1,[sp]
    add sp,sp,#0xd0
    ldr w8,[x21,#0x9c]
.globl hud_return
hud_return:
    nop
.balign 4
.globl suppress_damage
suppress_damage:
    // x0 is the GUI object at entry to the native draw function.
    sub sp,sp,#0x30
    stp x9,x10,[sp]
    stp x11,x12,[sp,#16]
    mrs x12,nzcv
    str x12,[sp,#32]
    adr x9,.Lhud_entry
    movz x10,#0x0770
    movk x10,#0xf9,lsl #16
    sub x9,x9,x10
    ldr x10,[x0]
    sub x10,x10,x9
    movz x11,#0x8878
    movk x11,#0x1da,lsl #16
    cmp x10,x11
    b.eq skip_damage
    movz x11,#0x8ac8
    movk x11,#0x1da,lsl #16
    cmp x10,x11
    b.eq skip_damage
    ldr x12,[sp,#32]
    msr nzcv,x12
    ldp x11,x12,[sp,#16]
    ldp x9,x10,[sp]
    add sp,sp,#0x30
    sub sp,sp,#0x80
.globl draw_return
draw_return:
    nop
skip_damage:
    ldr x12,[sp,#32]
    msr nzcv,x12
    ldp x11,x12,[sp,#16]
    ldp x9,x10,[sp]
    add sp,sp,#0x30
    ret
.balign 4
class_table:
    .word 0x21da1018
    .word 0x21da1258
    .word 0x21da1540
    .word 0x21da1980
    .word 0x21da1cb0
    .word 0x21da1f20
    .word 0x21da2180
    .word 0x21da23d0
    .word 0x21da2ab0
    .word 0x21da32c8
    .word 0x21da5a00
    .word 0x21da5d98
    .word 0x21da5fe8
    .word 0x21da62f0
    .word 0x21da6560
    .word 0x21da6908
    .word 0x21da6d40
    .word 0x21da7028
    .word 0x21da72d8
    .word 0x21da7550
    .word 0x21da7810
    .word 0x21da7b20
    .word 0x21da7de8
    .word 0x21da8038
    .word 0x21da8298
    .word 0x21da84f8
    .word 0x21da8d48
    .word 0x21da8f58
    .word 0x21da91a8
    .word 0x21da9818
    .word 0x21da9a68
    .word 0x21da9ca8
    .word 0x21da9ef8
    .word 0x21daa148
    .word 0x41daa358
    .word 0x21daad18
    .word 0x21daaf68
    .word 0x21dab1e8
    .word 0x21dab438
    .word 0x21dab818
    .word 0xc1dac1a8
    .word 0xc1dac438
    .word 0xc1dac6a8
    .word 0xc1dac918
    .word 0xc1dacb88
    .word 0x21dacdb8
    .word 0x21dacff8
    .word 0xc1dad268
    .word 0xc1dad4d8
    .word 0x61dad708
    .word 0x21dad948
    .word 0xc1dae110
    .word 0x21daec68
    .word 0x21daef88
    .word 0x81daf1f8
    .word 0x21daf5c0
    .word 0x21daf9b8
    .word 0x21dafc08
    .word 0x21dafee0
    .word 0x21db0130
    .word 0x21db0380
    .word 0x61db0668
    .word 0x61db08d8
    .word 0x61db0d90
    .word 0x61db1000
    .word 0x61db1298
    .word 0x61db14e0
    .word 0x61db1728
    .word 0x61db1970
    .word 0x61db1be0
    .word 0x61db1e28
    .word 0x61db2098
    .word 0x61db22b8
    .word 0x61db24d8
    .word 0x61db26f8
    .word 0x61db2918
    .word 0x61db2b38
    .word 0x61db2de0
    .word 0x21db34d8
    .word 0x21db3728
    .word 0x21db39e8
    .word 0x61db3c18
    .word 0x21db3e48
    .word 0x21db40e8
    .word 0x21db4318
    .word 0x21db4528
    .word 0x21db4788
    .word 0x21db49c8
    .word 0x21db4c08
    .word 0x21db4e50
    .word 0x21db5080
    .word 0x21db52b0
    .word 0x21db5550
    .word 0x21db57a0
    .word 0x21db59f0
    .word 0x21db5c40
    .word 0x21db60e0
    .word 0x21db62f0
    .word 0x21db6550
    .word 0x21db67e0
    .word 0x21db6a50
    .word 0x21db6ca0
    .word 0x21db6ef0
    .word 0x21db7140
    .word 0x21db7420
    .word 0x21db7670
    .word 0x21db78c0
    .word 0x21db7b20
    .word 0x21db7da8
    .word 0x21db8008
    .word 0x21db8258
    .word 0x21db84b8
    .word 0x21db8728
    .word 0x21db8988
    .word 0xe1db8b98
    .word 0xe1db8dc8
    .word 0xe1db9048
    .word 0xe1db92b0
    .word 0xe1db94c0
    .word 0x21dbb5c0
    .word 0x21dbba90
    .word 0x21dbbe08
    .word 0x21dbc020
    .word 0x21dbf6a8
    .word 0x21dbf8f8
    .word 0x21dbfb38
    .word 0x21dbfd88
    .word 0x21dbff98
    .word 0x21dc0200
    .word 0x21dc0468
    .word 0x21dc06b8
    .word 0x21dc0bc0
    .word 0x21de3270
    .word 0x21df3d98
    .word 0x21df3f60
    .word 0x21df4168
    .word 0
