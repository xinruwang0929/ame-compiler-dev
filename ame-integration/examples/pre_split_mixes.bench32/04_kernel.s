	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_zicsr2p0_zmmul1p0_zaamo1p0_zalrsc1p0_zca1p0_zcd1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	mhc_pre_split_mixes_fwd_kernel  # -- Begin function mhc_pre_split_mixes_fwd_kernel
	.p2align	1
	.type	mhc_pre_split_mixes_fwd_kernel,@function
mhc_pre_split_mixes_fwd_kernel:         # @mhc_pre_split_mixes_fwd_kernel
	.cfi_startproc
# %bb.0:
	addi	sp, sp, -496
	.cfi_def_cfa_offset 496
	sd	ra, 488(sp)                     # 8-byte Folded Spill
	sd	s0, 480(sp)                     # 8-byte Folded Spill
	sd	s1, 472(sp)                     # 8-byte Folded Spill
	sd	s2, 464(sp)                     # 8-byte Folded Spill
	sd	s3, 456(sp)                     # 8-byte Folded Spill
	sd	s4, 448(sp)                     # 8-byte Folded Spill
	sd	s5, 440(sp)                     # 8-byte Folded Spill
	sd	s6, 432(sp)                     # 8-byte Folded Spill
	sd	s7, 424(sp)                     # 8-byte Folded Spill
	sd	s8, 416(sp)                     # 8-byte Folded Spill
	sd	s9, 408(sp)                     # 8-byte Folded Spill
	sd	s10, 400(sp)                    # 8-byte Folded Spill
	sd	s11, 392(sp)                    # 8-byte Folded Spill
	fsd	fs0, 384(sp)                    # 8-byte Folded Spill
	fsd	fs1, 376(sp)                    # 8-byte Folded Spill
	fsd	fs2, 368(sp)                    # 8-byte Folded Spill
	fsd	fs3, 360(sp)                    # 8-byte Folded Spill
	.cfi_offset ra, -8
	.cfi_offset s0, -16
	.cfi_offset s1, -24
	.cfi_offset s2, -32
	.cfi_offset s3, -40
	.cfi_offset s4, -48
	.cfi_offset s5, -56
	.cfi_offset s6, -64
	.cfi_offset s7, -72
	.cfi_offset s8, -80
	.cfi_offset s9, -88
	.cfi_offset s10, -96
	.cfi_offset s11, -104
	.cfi_offset fs0, -112
	.cfi_offset fs1, -120
	.cfi_offset fs2, -128
	.cfi_offset fs3, -136
	addi	s0, sp, 496
	.cfi_def_cfa s0, 0
	li	a0, 23
	slli	a0, a0, 8
	sub	sp, sp, a0
	mv	s1, a3
	lui	a0, 1048574
	add	a0, a0, s0
	sd	a1, 1808(a0)                    # 8-byte Folded Spill
	li	a3, 0
	li	a6, 0
	ld	s8, 40(s0)
	addiw	a0, s1, 31
	addi	s10, s0, -2048
	addi	s10, s10, -144
	sraiw	a1, a0, 31
	addi	t3, s0, -2048
	addi	t3, t3, -656
	srliw	a1, a1, 27
	addi	s4, s0, -2048
	addi	s4, s4, -1168
	addw	a1, a1, a0
	lui	a2, 2
	addi	a2, a2, -1904
	sub	s6, s0, a2
	andi	a2, a1, -32
	sraiw	a1, a1, 5
	xor	a2, a2, a0
	snez	a2, a2
	srliw	a0, a0, 31
	and	a0, a0, a2
	lui	a2, 1048574
	add	a2, a2, s0
	sd	s1, 1888(a2)
	sd	a4, 1896(a2)
	sub	a1, a1, a0
	lui	a0, 1048574
	add	a0, a0, s0
	sd	a1, 1816(a0)                    # 8-byte Folded Spill
	fmv.w.x	fs0, zero
	lui	a0, 246333
	lui	a1, 260096
	addi	a0, a0, 1802
	fmv.w.x	fs1, a1
	fmv.w.x	fs2, a0
	li	t4, 23
	li	s9, 3
	lui	a0, 131840
	li	t5, 15
	addi	a0, a0, 288
	lui	a1, 1048574
	add	a1, a1, s0
	sd	a0, 1880(a1)                    # 8-byte Folded Spill
	j	.LBB0_2
.LBB0_1:                                #   in Loop: Header=BB0_2 Depth=1
	lui	a0, 1048574
	add	a0, a0, s0
	ld	a6, 1848(a0)                    # 8-byte Folded Reload
	addi	a6, a6, 1
	ld	a3, 1832(a0)                    # 8-byte Folded Reload
	addiw	a3, a3, 32
.LBB0_2:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_5 Depth 2
                                        #       Child Loop BB0_7 Depth 3
                                        #     Child Loop BB0_10 Depth 2
                                        #       Child Loop BB0_12 Depth 3
                                        #     Child Loop BB0_15 Depth 2
                                        #       Child Loop BB0_17 Depth 3
                                        #     Child Loop BB0_20 Depth 2
                                        #       Child Loop BB0_22 Depth 3
                                        #     Child Loop BB0_25 Depth 2
                                        #       Child Loop BB0_29 Depth 3
                                        #     Child Loop BB0_35 Depth 2
                                        #       Child Loop BB0_37 Depth 3
                                        #     Child Loop BB0_40 Depth 2
                                        #       Child Loop BB0_42 Depth 3
                                        #     Child Loop BB0_84 Depth 2
                                        #       Child Loop BB0_86 Depth 3
                                        #     Child Loop BB0_46 Depth 2
                                        #       Child Loop BB0_49 Depth 3
                                        #         Child Loop BB0_52 Depth 4
                                        #           Child Loop BB0_55 Depth 5
                                        #         Child Loop BB0_60 Depth 4
                                        #           Child Loop BB0_63 Depth 5
                                        #         Child Loop BB0_68 Depth 4
                                        #           Child Loop BB0_71 Depth 5
                                        #         Child Loop BB0_76 Depth 4
                                        #           Child Loop BB0_79 Depth 5
                                        #     Child Loop BB0_90 Depth 2
                                        #       Child Loop BB0_94 Depth 3
                                        #     Child Loop BB0_100 Depth 2
                                        #       Child Loop BB0_104 Depth 3
                                        #     Child Loop BB0_110 Depth 2
                                        #       Child Loop BB0_114 Depth 3
	lui	a0, 1048574
	add	a0, a0, s0
	ld	a0, 1816(a0)                    # 8-byte Folded Reload
	bge	a6, a0, .LBB0_118
# %bb.3:                                #   in Loop: Header=BB0_2 Depth=1
	li	a1, 0
	li	a2, 0
	slli	a4, a3, 6
	slli	a0, a3, 5
	lui	a5, 1048574
	add	a5, a5, s0
	sd	a3, 1832(a5)                    # 8-byte Folded Spill
	slli	a3, a3, 4
	sd	a3, 1840(a5)                    # 8-byte Folded Spill
	lui	a3, 1048574
	add	a3, a3, s0
	sd	a4, 1824(a3)                    # 8-byte Folded Spill
	add	a0, a0, a4
	j	.LBB0_5
.LBB0_4:                                #   in Loop: Header=BB0_5 Depth=2
	addi	a2, a2, 1
	addi	a1, a1, 96
.LBB0_5:                                #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_7 Depth 3
	li	a3, 31
	blt	a3, a2, .LBB0_8
# %bb.6:                                #   in Loop: Header=BB0_5 Depth=2
	li	a3, 0
	mv	a4, a1
	bltz	t4, .LBB0_4
.LBB0_7:                                #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	add	a5, s6, a4
	sw	zero, 0(a5)
	addi	a3, a3, 1
	addi	a4, a4, 4
	bge	t4, a3, .LBB0_7
	j	.LBB0_4
.LBB0_8:                                #   in Loop: Header=BB0_2 Depth=1
	li	a1, 0
	li	a2, 0
	j	.LBB0_10
.LBB0_9:                                #   in Loop: Header=BB0_10 Depth=2
	addi	a2, a2, 1
	addi	a1, a1, 16
.LBB0_10:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_12 Depth 3
	li	a3, 31
	blt	a3, a2, .LBB0_13
# %bb.11:                               #   in Loop: Header=BB0_10 Depth=2
	li	a3, 0
	mv	a4, a1
	bltz	s9, .LBB0_9
.LBB0_12:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_10 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	add	a5, s4, a4
	sw	zero, 0(a5)
	addi	a3, a3, 1
	addi	a4, a4, 4
	bge	s9, a3, .LBB0_12
	j	.LBB0_9
.LBB0_13:                               #   in Loop: Header=BB0_2 Depth=1
	li	a1, 0
	li	a2, 0
	j	.LBB0_15
.LBB0_14:                               #   in Loop: Header=BB0_15 Depth=2
	addi	a2, a2, 1
	addi	a1, a1, 16
.LBB0_15:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_17 Depth 3
	li	a3, 31
	blt	a3, a2, .LBB0_18
# %bb.16:                               #   in Loop: Header=BB0_15 Depth=2
	li	a3, 0
	mv	a4, a1
	bltz	s9, .LBB0_14
.LBB0_17:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_15 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	add	a5, t3, a4
	sw	zero, 0(a5)
	addi	a3, a3, 1
	addi	a4, a4, 4
	bge	s9, a3, .LBB0_17
	j	.LBB0_14
.LBB0_18:                               #   in Loop: Header=BB0_2 Depth=1
	li	a1, 0
	li	a2, 0
	j	.LBB0_20
.LBB0_19:                               #   in Loop: Header=BB0_20 Depth=2
	addi	a2, a2, 1
	addi	a1, a1, 64
.LBB0_20:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_22 Depth 3
	li	a3, 31
	blt	a3, a2, .LBB0_23
# %bb.21:                               #   in Loop: Header=BB0_20 Depth=2
	li	a3, 0
	mv	a4, a1
	bltz	t5, .LBB0_19
.LBB0_22:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_20 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	add	a5, s10, a4
	sw	zero, 0(a5)
	addi	a3, a3, 1
	addi	a4, a4, 4
	bge	t5, a3, .LBB0_22
	j	.LBB0_19
.LBB0_23:                               #   in Loop: Header=BB0_2 Depth=1
	li	a1, 0
	li	a2, 0
	lui	a3, 1048574
	add	a3, a3, s0
	ld	a3, 1808(a3)                    # 8-byte Folded Reload
	add	a0, a0, a3
	lui	a3, 1048574
	add	a3, a3, s0
	sd	a6, 1848(a3)                    # 8-byte Folded Spill
	j	.LBB0_25
.LBB0_24:                               #   in Loop: Header=BB0_25 Depth=2
	addi	a2, a2, 1
	addi	a1, a1, 96
	lui	a3, 1048574
	add	a3, a3, s0
	ld	a6, 1848(a3)                    # 8-byte Folded Reload
.LBB0_25:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_29 Depth 3
	slliw	s2, a6, 5
	li	a3, 31
	blt	a3, a2, .LBB0_33
# %bb.26:                               #   in Loop: Header=BB0_25 Depth=2
	li	a3, 0
	mv	a4, a1
	j	.LBB0_29
.LBB0_27:                               #   in Loop: Header=BB0_29 Depth=3
	add	a5, s6, a4
	fsw	fa5, 0(a5)
.LBB0_28:                               #   in Loop: Header=BB0_29 Depth=3
	addi	a3, a3, 1
	addi	a4, a4, 4
.LBB0_29:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_25 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	blt	t4, a3, .LBB0_24
# %bb.30:                               #   in Loop: Header=BB0_29 Depth=3
	slti	a6, a2, 32
	slti	a5, a3, 24
	or	a7, a2, a3
	and	a6, a6, a5
	srli	a7, a7, 63
	xori	a6, a6, 1
	or	a6, a6, a7
	bnez	a6, .LBB0_28
# %bb.31:                               #   in Loop: Header=BB0_29 Depth=3
	add	a6, a2, s2
	or	a7, a6, a3
	slt	a6, a6, s1
	xori	a6, a6, 1
	srli	a7, a7, 63
	xori	a5, a5, 1
	or	a6, a7, a6
	or	a5, a6, a5
	fmv.s	fa5, fs0
	bnez	a5, .LBB0_27
# %bb.32:                               #   in Loop: Header=BB0_29 Depth=3
	add	a5, a0, a4
	flw	fa5, 0(a5)
	j	.LBB0_27
.LBB0_33:                               #   in Loop: Header=BB0_2 Depth=1
	li	a1, 0
	li	s11, 0
	ld	a0, 0(s0)
	flw	fs3, 0(a0)
	li	a2, 0
	j	.LBB0_35
.LBB0_34:                               #   in Loop: Header=BB0_35 Depth=2
	lui	a0, 1048574
	add	a0, a0, s0
	ld	a2, 1864(a0)                    # 8-byte Folded Reload
	addi	a2, a2, 1
	addi	s11, s11, 16
	ld	a1, 1872(a0)                    # 8-byte Folded Reload
	addi	a1, a1, 96
	addi	t3, s0, -2048
	addi	t3, t3, -656
	li	t4, 23
.LBB0_35:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_37 Depth 3
	li	a0, 31
	blt	a0, a2, .LBB0_38
# %bb.36:                               #   in Loop: Header=BB0_35 Depth=2
	lui	a0, 1048574
	add	a0, a0, s0
	sd	a2, 1864(a0)                    # 8-byte Folded Spill
	li	s7, 0
	li	s5, 0
	sd	a1, 1872(a0)                    # 8-byte Folded Spill
	add	s3, s6, a1
	bltz	s9, .LBB0_34
.LBB0_37:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_35 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	add	a0, s3, s7
	flw	fa5, 0(a0)
	add	a0, s8, s7
	flw	fa4, 0(a0)
	fmul.s	fa5, fa5, fs3
	fadd.s	fa5, fa5, fa4
	fsub.s	fa0, fs0, fa5
	call	expf
	fadd.s	fa5, fa0, fs1
	fdiv.s	fa5, fs1, fa5
	fadd.s	fa5, fa5, fs2
	add	a0, s4, s11
	add	a0, a0, s7
	fsw	fa5, 0(a0)
	addi	s5, s5, 1
	addi	s7, s7, 4
	bge	s9, s5, .LBB0_37
	j	.LBB0_34
.LBB0_38:                               #   in Loop: Header=BB0_2 Depth=1
	li	a1, 0
	li	s3, 0
	ld	a0, 0(s0)
	flw	fs3, 4(a0)
	li	a2, 0
	j	.LBB0_40
.LBB0_39:                               #   in Loop: Header=BB0_40 Depth=2
	lui	a0, 1048574
	add	a0, a0, s0
	ld	a2, 1856(a0)                    # 8-byte Folded Reload
	addi	a2, a2, 1
	ld	s3, 1864(a0)                    # 8-byte Folded Reload
	addi	s3, s3, 16
	ld	a1, 1872(a0)                    # 8-byte Folded Reload
	addi	a1, a1, 96
	addi	t3, s0, -2048
	addi	t3, t3, -656
	addi	s4, s0, -2048
	addi	s4, s4, -1168
	li	t4, 23
.LBB0_40:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_42 Depth 3
	li	a0, 31
	blt	a0, a2, .LBB0_43
# %bb.41:                               #   in Loop: Header=BB0_40 Depth=2
	lui	a0, 1048574
	add	a0, a0, s0
	sd	a2, 1856(a0)                    # 8-byte Folded Spill
	addi	s4, s0, -2048
	addi	s4, s4, -656
	li	s5, 0
	li	s7, 16
	sd	a1, 1872(a0)                    # 8-byte Folded Spill
	add	s11, s6, a1
	sd	s3, 1864(a0)                    # 8-byte Folded Spill
	bltz	s9, .LBB0_39
.LBB0_42:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_40 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	add	a0, s11, s7
	flw	fa5, 0(a0)
	add	a0, s8, s7
	flw	fa4, 0(a0)
	fmul.s	fa5, fa5, fs3
	fadd.s	fa5, fa5, fa4
	fsub.s	fa0, fs0, fa5
	call	expf
	fadd.s	fa5, fa0, fs1
	fdiv.s	fa5, fs1, fa5
	fadd.s	fa5, fa5, fa5
	add	a0, s4, s3
	addi	s5, s5, 1
	fsw	fa5, 0(a0)
	addi	s3, s3, 4
	addi	s7, s7, 4
	bge	s9, s5, .LBB0_42
	j	.LBB0_39
.LBB0_43:                               #   in Loop: Header=BB0_2 Depth=1
	ld	a0, 0(s0)
	flw	fa5, 8(a0)
	ame.acquire	a0, zero
	andi	a0, a0, 1
	beqz	a0, .LBB0_82
# %bb.44:                               #   in Loop: Header=BB0_2 Depth=1
	mv	a0, sp
	addi	a1, sp, -64
	mv	sp, a1
	li	a2, 0
	li	a3, 0
	li	a4, 32
	li	t5, 15
	j	.LBB0_46
.LBB0_45:                               #   in Loop: Header=BB0_46 Depth=2
	addi	a3, a3, 4
	addi	a4, a4, 384
	addi	a2, a2, 256
.LBB0_46:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_49 Depth 3
                                        #         Child Loop BB0_52 Depth 4
                                        #           Child Loop BB0_55 Depth 5
                                        #         Child Loop BB0_60 Depth 4
                                        #           Child Loop BB0_63 Depth 5
                                        #         Child Loop BB0_68 Depth 4
                                        #           Child Loop BB0_71 Depth 5
                                        #         Child Loop BB0_76 Depth 4
                                        #           Child Loop BB0_79 Depth 5
	li	a5, 31
	blt	a5, a3, .LBB0_87
# %bb.47:                               #   in Loop: Header=BB0_46 Depth=2
	li	a5, 0
	li	a6, 32
	mv	a7, a2
	mv	t3, a4
	j	.LBB0_49
.LBB0_48:                               #   in Loop: Header=BB0_49 Depth=3
	addi	a5, a5, 4
	addi	t3, t3, 16
	addi	a6, a6, 16
	addi	a7, a7, 16
	li	t4, 23
	li	t5, 15
.LBB0_49:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_46 Depth=2
                                        # =>    This Loop Header: Depth=3
                                        #         Child Loop BB0_52 Depth 4
                                        #           Child Loop BB0_55 Depth 5
                                        #         Child Loop BB0_60 Depth 4
                                        #           Child Loop BB0_63 Depth 5
                                        #         Child Loop BB0_68 Depth 4
                                        #           Child Loop BB0_71 Depth 5
                                        #         Child Loop BB0_76 Depth 4
                                        #           Child Loop BB0_79 Depth 5
	blt	t5, a5, .LBB0_45
# %bb.50:                               #   in Loop: Header=BB0_49 Depth=3
	li	t4, 0
	li	t5, 0
	mv	t6, t3
	j	.LBB0_52
.LBB0_51:                               #   in Loop: Header=BB0_52 Depth=4
	addi	t5, t5, 1
	addi	t4, t4, 16
	addi	t6, t6, 96
.LBB0_52:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_46 Depth=2
                                        #       Parent Loop BB0_49 Depth=3
                                        # =>      This Loop Header: Depth=4
                                        #           Child Loop BB0_55 Depth 5
	blt	s9, t5, .LBB0_58
# %bb.53:                               #   in Loop: Header=BB0_52 Depth=4
	li	s5, 0
	mv	s7, t6
	mv	s3, t4
	j	.LBB0_55
.LBB0_54:                               #   in Loop: Header=BB0_55 Depth=5
	add	s11, a1, s3
	addi	s5, s5, 1
	fsw	fa4, 0(s11)
	addi	s3, s3, 4
	addi	s7, s7, 4
.LBB0_55:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_46 Depth=2
                                        #       Parent Loop BB0_49 Depth=3
                                        #         Parent Loop BB0_52 Depth=4
                                        # =>        This Inner Loop Header: Depth=5
	blt	s9, s5, .LBB0_51
# %bb.56:                               #   in Loop: Header=BB0_55 Depth=5
	add	s11, a3, t5
	add	ra, a5, s5
	sltiu	s11, s11, 32
	sltiu	ra, ra, 16
	and	s11, s11, ra
	fmv.s	fa4, fs0
	beqz	s11, .LBB0_54
# %bb.57:                               #   in Loop: Header=BB0_55 Depth=5
	add	s11, s6, s7
	flw	fa4, 0(s11)
	j	.LBB0_54
.LBB0_58:                               #   in Loop: Header=BB0_49 Depth=3
	li	t4, 0
	lui	t5, 1048574
	add	t5, t5, s0
	ld	t5, 1880(t5)                    # 8-byte Folded Reload
	msettyp	m0, t5
	mls.rm	m0, a1
	li	t5, 0
	j	.LBB0_60
.LBB0_59:                               #   in Loop: Header=BB0_60 Depth=4
	addi	t5, t5, 1
	addi	t4, t4, 16
.LBB0_60:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_46 Depth=2
                                        #       Parent Loop BB0_49 Depth=3
                                        # =>      This Loop Header: Depth=4
                                        #           Child Loop BB0_63 Depth 5
	blt	s9, t5, .LBB0_66
# %bb.61:                               #   in Loop: Header=BB0_60 Depth=4
	li	t6, 0
	mv	s5, a6
	mv	s3, t4
	j	.LBB0_63
.LBB0_62:                               #   in Loop: Header=BB0_63 Depth=5
	add	s7, a1, s3
	addi	t6, t6, 1
	fsw	fa4, 0(s7)
	addi	s3, s3, 4
	addi	s5, s5, 4
.LBB0_63:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_46 Depth=2
                                        #       Parent Loop BB0_49 Depth=3
                                        #         Parent Loop BB0_60 Depth=4
                                        # =>        This Inner Loop Header: Depth=5
	blt	s9, t6, .LBB0_59
# %bb.64:                               #   in Loop: Header=BB0_63 Depth=5
	add	s7, a3, t5
	add	s11, a5, t6
	sltiu	s7, s7, 32
	sltiu	s11, s11, 16
	and	s7, s7, s11
	fmv.s	fa4, fs0
	beqz	s7, .LBB0_62
# %bb.65:                               #   in Loop: Header=BB0_63 Depth=5
	add	s7, s8, s5
	flw	fa4, 0(s7)
	j	.LBB0_62
.LBB0_66:                               #   in Loop: Header=BB0_49 Depth=3
	li	t4, 0
	lui	t5, 1048574
	add	t5, t5, s0
	ld	t5, 1880(t5)                    # 8-byte Folded Reload
	msettyp	m1, t5
	mls.rm	m1, a1
	li	t5, 0
	j	.LBB0_68
.LBB0_67:                               #   in Loop: Header=BB0_68 Depth=4
	addi	t5, t5, 1
	addi	t4, t4, 16
.LBB0_68:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_46 Depth=2
                                        #       Parent Loop BB0_49 Depth=3
                                        # =>      This Loop Header: Depth=4
                                        #           Child Loop BB0_71 Depth 5
	blt	s9, t5, .LBB0_74
# %bb.69:                               #   in Loop: Header=BB0_68 Depth=4
	li	t6, 0
	mv	s3, t4
	j	.LBB0_71
.LBB0_70:                               #   in Loop: Header=BB0_71 Depth=5
	add	s5, a1, s3
	fsw	fa4, 0(s5)
	addi	t6, t6, 1
	addi	s3, s3, 4
.LBB0_71:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_46 Depth=2
                                        #       Parent Loop BB0_49 Depth=3
                                        #         Parent Loop BB0_68 Depth=4
                                        # =>        This Inner Loop Header: Depth=5
	blt	s9, t6, .LBB0_67
# %bb.72:                               #   in Loop: Header=BB0_71 Depth=5
	add	s5, a3, t5
	add	s7, a5, t6
	sltiu	s5, s5, 32
	sltiu	s7, s7, 16
	and	s5, s5, s7
	fmv.s	fa4, fa5
	bnez	s5, .LBB0_70
# %bb.73:                               #   in Loop: Header=BB0_71 Depth=5
	fmv.s	fa4, fs0
	j	.LBB0_70
.LBB0_74:                               #   in Loop: Header=BB0_49 Depth=3
	li	t4, 0
	li	t5, 0
	lui	t6, 1048574
	add	t6, t6, s0
	ld	t6, 1880(t6)                    # 8-byte Folded Reload
	msettyp	m2, t6
	mls.rm	m2, a1
	msettyp	m3, t6
	mmul.ew	m3, m0, m2
	msettyp	m0, t6
	madd.ew	m0, m3, m1
	mss.rm	m0, a1
	mv	t6, a7
	j	.LBB0_76
.LBB0_75:                               #   in Loop: Header=BB0_76 Depth=4
	addi	t5, t5, 1
	addi	t4, t4, 16
	addi	t6, t6, 64
.LBB0_76:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_46 Depth=2
                                        #       Parent Loop BB0_49 Depth=3
                                        # =>      This Loop Header: Depth=4
                                        #           Child Loop BB0_79 Depth 5
	blt	s9, t5, .LBB0_48
# %bb.77:                               #   in Loop: Header=BB0_76 Depth=4
	li	s3, 0
	mv	s5, t6
	mv	s7, t4
	j	.LBB0_79
.LBB0_78:                               #   in Loop: Header=BB0_79 Depth=5
	addi	s3, s3, 1
	addi	s7, s7, 4
	addi	s5, s5, 4
.LBB0_79:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_46 Depth=2
                                        #       Parent Loop BB0_49 Depth=3
                                        #         Parent Loop BB0_76 Depth=4
                                        # =>        This Inner Loop Header: Depth=5
	blt	s9, s3, .LBB0_75
# %bb.80:                               #   in Loop: Header=BB0_79 Depth=5
	add	s11, a3, t5
	add	ra, a5, s3
	sltiu	s11, s11, 32
	sltiu	ra, ra, 16
	and	s11, s11, ra
	beqz	s11, .LBB0_78
# %bb.81:                               #   in Loop: Header=BB0_79 Depth=5
	add	s11, a1, s7
	flw	fa4, 0(s11)
	add	s11, s10, s5
	fsw	fa4, 0(s11)
	j	.LBB0_78
.LBB0_82:                               #   in Loop: Header=BB0_2 Depth=1
	li	a1, 0
	li	a2, 0
	li	t5, 15
	j	.LBB0_84
.LBB0_83:                               #   in Loop: Header=BB0_84 Depth=2
	addi	a2, a2, 1
	addi	a1, a1, 64
	addi	a0, a0, 96
.LBB0_84:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_86 Depth 3
	li	a3, 31
	blt	a3, a2, .LBB0_88
# %bb.85:                               #   in Loop: Header=BB0_84 Depth=2
	li	a3, 0
	li	a4, 32
	mv	a5, a1
	bltz	t5, .LBB0_83
.LBB0_86:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_84 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	add	a6, s6, a0
	add	a6, a6, a4
	flw	fa4, 0(a6)
	add	a6, s8, a4
	flw	fa3, 0(a6)
	fmul.s	fa4, fa4, fa5
	fadd.s	fa4, fa4, fa3
	add	a6, s10, a5
	addi	a3, a3, 1
	fsw	fa4, 0(a6)
	addi	a5, a5, 4
	addi	a4, a4, 4
	bge	t5, a3, .LBB0_86
	j	.LBB0_83
.LBB0_87:                               #   in Loop: Header=BB0_2 Depth=1
	mv	sp, a0
	ame.release
	addi	t3, s0, -2048
	addi	t3, t3, -656
.LBB0_88:                               #   in Loop: Header=BB0_2 Depth=1
	li	a0, 0
	li	a1, 0
	ld	a2, 80(s0)
	lui	a3, 1048574
	add	a3, a3, s0
	ld	a3, 1840(a3)                    # 8-byte Folded Reload
	add	a2, a2, a3
	j	.LBB0_90
.LBB0_89:                               #   in Loop: Header=BB0_90 Depth=2
	addi	a1, a1, 1
	addi	a0, a0, 16
.LBB0_90:                               #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_94 Depth 3
	li	a3, 31
	blt	a3, a1, .LBB0_98
# %bb.91:                               #   in Loop: Header=BB0_90 Depth=2
	li	a3, 0
	mv	a4, a0
	j	.LBB0_94
.LBB0_92:                               #   in Loop: Header=BB0_94 Depth=3
	add	a5, a2, a4
	fsw	fa5, 0(a5)
.LBB0_93:                               #   in Loop: Header=BB0_94 Depth=3
	addi	a3, a3, 1
	addi	a4, a4, 4
.LBB0_94:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_90 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	blt	s9, a3, .LBB0_89
# %bb.95:                               #   in Loop: Header=BB0_94 Depth=3
	add	a5, a1, s2
	slt	a6, a5, s1
	or	a5, a5, a3
	xori	a6, a6, 1
	srli	a7, a5, 63
	slti	a5, a3, 4
	or	a6, a7, a6
	xori	a7, a5, 1
	or	a6, a6, a7
	bnez	a6, .LBB0_93
# %bb.96:                               #   in Loop: Header=BB0_94 Depth=3
	slti	a6, a1, 32
	or	a7, a1, a3
	and	a5, a6, a5
	srli	a6, a7, 63
	xori	a5, a5, 1
	or	a5, a5, a6
	fmv.s	fa5, fs0
	bnez	a5, .LBB0_92
# %bb.97:                               #   in Loop: Header=BB0_94 Depth=3
	add	a5, s4, a4
	flw	fa5, 0(a5)
	j	.LBB0_92
.LBB0_98:                               #   in Loop: Header=BB0_2 Depth=1
	li	a0, 0
	li	a1, 0
	ld	a2, 136(s0)
	lui	a3, 1048574
	add	a3, a3, s0
	ld	a3, 1840(a3)                    # 8-byte Folded Reload
	add	a2, a2, a3
	j	.LBB0_100
.LBB0_99:                               #   in Loop: Header=BB0_100 Depth=2
	addi	a1, a1, 1
	addi	a0, a0, 16
.LBB0_100:                              #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_104 Depth 3
	li	a3, 31
	blt	a3, a1, .LBB0_108
# %bb.101:                              #   in Loop: Header=BB0_100 Depth=2
	li	a3, 0
	mv	a4, a0
	j	.LBB0_104
.LBB0_102:                              #   in Loop: Header=BB0_104 Depth=3
	add	a5, a2, a4
	fsw	fa5, 0(a5)
.LBB0_103:                              #   in Loop: Header=BB0_104 Depth=3
	addi	a3, a3, 1
	addi	a4, a4, 4
.LBB0_104:                              #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_100 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	blt	s9, a3, .LBB0_99
# %bb.105:                              #   in Loop: Header=BB0_104 Depth=3
	add	a5, a1, s2
	slt	a6, a5, s1
	or	a5, a5, a3
	xori	a6, a6, 1
	srli	a7, a5, 63
	slti	a5, a3, 4
	or	a6, a7, a6
	xori	a7, a5, 1
	or	a6, a6, a7
	bnez	a6, .LBB0_103
# %bb.106:                              #   in Loop: Header=BB0_104 Depth=3
	slti	a6, a1, 32
	or	a7, a1, a3
	and	a5, a6, a5
	srli	a6, a7, 63
	xori	a5, a5, 1
	or	a5, a5, a6
	fmv.s	fa5, fs0
	bnez	a5, .LBB0_102
# %bb.107:                              #   in Loop: Header=BB0_104 Depth=3
	add	a5, t3, a4
	flw	fa5, 0(a5)
	j	.LBB0_102
.LBB0_108:                              #   in Loop: Header=BB0_2 Depth=1
	li	a0, 0
	li	a1, 0
	ld	a2, 192(s0)
	lui	a3, 1048574
	add	a3, a3, s0
	ld	a3, 1824(a3)                    # 8-byte Folded Reload
	add	a2, a2, a3
	j	.LBB0_110
.LBB0_109:                              #   in Loop: Header=BB0_110 Depth=2
	addi	a1, a1, 1
	addi	a0, a0, 64
.LBB0_110:                              #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_114 Depth 3
	li	a3, 31
	blt	a3, a1, .LBB0_1
# %bb.111:                              #   in Loop: Header=BB0_110 Depth=2
	li	a3, 0
	mv	a4, a0
	j	.LBB0_114
.LBB0_112:                              #   in Loop: Header=BB0_114 Depth=3
	add	a5, a2, a4
	fsw	fa5, 0(a5)
.LBB0_113:                              #   in Loop: Header=BB0_114 Depth=3
	addi	a3, a3, 1
	addi	a4, a4, 4
.LBB0_114:                              #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_110 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	blt	t5, a3, .LBB0_109
# %bb.115:                              #   in Loop: Header=BB0_114 Depth=3
	add	a5, a1, s2
	slt	a6, a5, s1
	or	a5, a5, a3
	xori	a6, a6, 1
	srli	a7, a5, 63
	slti	a5, a3, 16
	or	a6, a7, a6
	xori	a7, a5, 1
	or	a6, a6, a7
	bnez	a6, .LBB0_113
# %bb.116:                              #   in Loop: Header=BB0_114 Depth=3
	slti	a6, a1, 32
	or	a7, a1, a3
	and	a5, a6, a5
	srli	a6, a7, 63
	xori	a5, a5, 1
	or	a5, a5, a6
	fmv.s	fa5, fs0
	bnez	a5, .LBB0_112
# %bb.117:                              #   in Loop: Header=BB0_114 Depth=3
	add	a5, s10, a4
	flw	fa5, 0(a5)
	j	.LBB0_112
.LBB0_118:
	addi	sp, s0, -496
	.cfi_def_cfa sp, 496
	ld	ra, 488(sp)                     # 8-byte Folded Reload
	ld	s0, 480(sp)                     # 8-byte Folded Reload
	ld	s1, 472(sp)                     # 8-byte Folded Reload
	ld	s2, 464(sp)                     # 8-byte Folded Reload
	ld	s3, 456(sp)                     # 8-byte Folded Reload
	ld	s4, 448(sp)                     # 8-byte Folded Reload
	ld	s5, 440(sp)                     # 8-byte Folded Reload
	ld	s6, 432(sp)                     # 8-byte Folded Reload
	ld	s7, 424(sp)                     # 8-byte Folded Reload
	ld	s8, 416(sp)                     # 8-byte Folded Reload
	ld	s9, 408(sp)                     # 8-byte Folded Reload
	ld	s10, 400(sp)                    # 8-byte Folded Reload
	ld	s11, 392(sp)                    # 8-byte Folded Reload
	fld	fs0, 384(sp)                    # 8-byte Folded Reload
	fld	fs1, 376(sp)                    # 8-byte Folded Reload
	fld	fs2, 368(sp)                    # 8-byte Folded Reload
	fld	fs3, 360(sp)                    # 8-byte Folded Reload
	.cfi_restore ra
	.cfi_restore s0
	.cfi_restore s1
	.cfi_restore s2
	.cfi_restore s3
	.cfi_restore s4
	.cfi_restore s5
	.cfi_restore s6
	.cfi_restore s7
	.cfi_restore s8
	.cfi_restore s9
	.cfi_restore s10
	.cfi_restore s11
	.cfi_restore fs0
	.cfi_restore fs1
	.cfi_restore fs2
	.cfi_restore fs3
	addi	sp, sp, 496
	.cfi_def_cfa_offset 0
	ret
.Lfunc_end0:
	.size	mhc_pre_split_mixes_fwd_kernel, .Lfunc_end0-mhc_pre_split_mixes_fwd_kernel
	.cfi_endproc
                                        # -- End function
	.globl	_mlir_ciface_mhc_pre_split_mixes_fwd_kernel # -- Begin function _mlir_ciface_mhc_pre_split_mixes_fwd_kernel
	.p2align	1
	.type	_mlir_ciface_mhc_pre_split_mixes_fwd_kernel,@function
_mlir_ciface_mhc_pre_split_mixes_fwd_kernel: # @_mlir_ciface_mhc_pre_split_mixes_fwd_kernel
	.cfi_startproc
# %bb.0:
	addi	sp, sp, -448
	.cfi_def_cfa_offset 448
	sd	ra, 440(sp)                     # 8-byte Folded Spill
	sd	s0, 432(sp)                     # 8-byte Folded Spill
	sd	s1, 424(sp)                     # 8-byte Folded Spill
	sd	s2, 416(sp)                     # 8-byte Folded Spill
	sd	s3, 408(sp)                     # 8-byte Folded Spill
	sd	s4, 400(sp)                     # 8-byte Folded Spill
	sd	s5, 392(sp)                     # 8-byte Folded Spill
	sd	s6, 384(sp)                     # 8-byte Folded Spill
	sd	s7, 376(sp)                     # 8-byte Folded Spill
	sd	s8, 368(sp)                     # 8-byte Folded Spill
	sd	s9, 360(sp)                     # 8-byte Folded Spill
	sd	s10, 352(sp)                    # 8-byte Folded Spill
	sd	s11, 344(sp)                    # 8-byte Folded Spill
	.cfi_offset ra, -8
	.cfi_offset s0, -16
	.cfi_offset s1, -24
	.cfi_offset s2, -32
	.cfi_offset s3, -40
	.cfi_offset s4, -48
	.cfi_offset s5, -56
	.cfi_offset s6, -64
	.cfi_offset s7, -72
	.cfi_offset s8, -80
	.cfi_offset s9, -88
	.cfi_offset s10, -96
	.cfi_offset s11, -104
	mv	t3, a5
	mv	t5, a3
	mv	a3, a0
	ld	a0, 32(a0)
	sd	a0, 320(sp)                     # 8-byte Folded Spill
	ld	a0, 40(a3)
	sd	a0, 328(sp)                     # 8-byte Folded Spill
	ld	a0, 48(a3)
	sd	a0, 336(sp)                     # 8-byte Folded Spill
	ld	a0, 0(a3)
	sd	a0, 264(sp)                     # 8-byte Folded Spill
	ld	a0, 8(a3)
	sd	a0, 272(sp)                     # 8-byte Folded Spill
	ld	a0, 16(a3)
	sd	a0, 280(sp)                     # 8-byte Folded Spill
	ld	a0, 24(a3)
	sd	a0, 288(sp)                     # 8-byte Folded Spill
	ld	a0, 0(a1)
	sd	a0, 312(sp)                     # 8-byte Folded Spill
	ld	a0, 8(a1)
	sd	a0, 256(sp)                     # 8-byte Folded Spill
	ld	a0, 16(a1)
	sd	a0, 248(sp)                     # 8-byte Folded Spill
	ld	a0, 24(a1)
	sd	a0, 304(sp)                     # 8-byte Folded Spill
	ld	a0, 32(a1)
	sd	a0, 296(sp)                     # 8-byte Folded Spill
	ld	a0, 0(a2)
	sd	a0, 240(sp)                     # 8-byte Folded Spill
	ld	s5, 8(a2)
	ld	s6, 16(a2)
	ld	s7, 24(a2)
	ld	s4, 32(a2)
	ld	s8, 0(t5)
	ld	s9, 8(t5)
	ld	s10, 16(t5)
	ld	s11, 24(t5)
	ld	ra, 32(t5)
	ld	s3, 40(t5)
	ld	s2, 48(t5)
	ld	t6, 0(a4)
	ld	s0, 8(a4)
	ld	t5, 16(a4)
	ld	s1, 24(a4)
	ld	a6, 32(a4)
	ld	a5, 40(a4)
	ld	t4, 48(a4)
	ld	a7, 0(t3)
	ld	a3, 8(t3)
	ld	a1, 16(t3)
	ld	a2, 24(t3)
	ld	a4, 32(t3)
	ld	a0, 40(t3)
	ld	t3, 48(t3)
	sd	a0, 224(sp)
	sd	t3, 232(sp)
	sd	a3, 192(sp)
	sd	a1, 200(sp)
	sd	a2, 208(sp)
	sd	a4, 216(sp)
	sd	a6, 160(sp)
	sd	a5, 168(sp)
	sd	t4, 176(sp)
	sd	a7, 184(sp)
	sd	t6, 128(sp)
	sd	s0, 136(sp)
	sd	t5, 144(sp)
	sd	s1, 152(sp)
	sd	s11, 96(sp)
	sd	ra, 104(sp)
	sd	s3, 112(sp)
	sd	s2, 120(sp)
	sd	s4, 64(sp)
	sd	s8, 72(sp)
	sd	s9, 80(sp)
	sd	s10, 88(sp)
	ld	a0, 240(sp)                     # 8-byte Folded Reload
	sd	a0, 32(sp)
	sd	s5, 40(sp)
	sd	s6, 48(sp)
	sd	s7, 56(sp)
	ld	a0, 256(sp)                     # 8-byte Folded Reload
	sd	a0, 0(sp)
	ld	a0, 248(sp)                     # 8-byte Folded Reload
	sd	a0, 8(sp)
	ld	a0, 264(sp)                     # 8-byte Folded Reload
	ld	a1, 272(sp)                     # 8-byte Folded Reload
	ld	a2, 280(sp)                     # 8-byte Folded Reload
	ld	a3, 288(sp)                     # 8-byte Folded Reload
	ld	a4, 320(sp)                     # 8-byte Folded Reload
	ld	a5, 328(sp)                     # 8-byte Folded Reload
	ld	a6, 336(sp)                     # 8-byte Folded Reload
	ld	a7, 312(sp)                     # 8-byte Folded Reload
	ld	t3, 304(sp)                     # 8-byte Folded Reload
	sd	t3, 16(sp)
	ld	t3, 296(sp)                     # 8-byte Folded Reload
	sd	t3, 24(sp)
	call	mhc_pre_split_mixes_fwd_kernel
	ld	ra, 440(sp)                     # 8-byte Folded Reload
	ld	s0, 432(sp)                     # 8-byte Folded Reload
	ld	s1, 424(sp)                     # 8-byte Folded Reload
	ld	s2, 416(sp)                     # 8-byte Folded Reload
	ld	s3, 408(sp)                     # 8-byte Folded Reload
	ld	s4, 400(sp)                     # 8-byte Folded Reload
	ld	s5, 392(sp)                     # 8-byte Folded Reload
	ld	s6, 384(sp)                     # 8-byte Folded Reload
	ld	s7, 376(sp)                     # 8-byte Folded Reload
	ld	s8, 368(sp)                     # 8-byte Folded Reload
	ld	s9, 360(sp)                     # 8-byte Folded Reload
	ld	s10, 352(sp)                    # 8-byte Folded Reload
	ld	s11, 344(sp)                    # 8-byte Folded Reload
	.cfi_restore ra
	.cfi_restore s0
	.cfi_restore s1
	.cfi_restore s2
	.cfi_restore s3
	.cfi_restore s4
	.cfi_restore s5
	.cfi_restore s6
	.cfi_restore s7
	.cfi_restore s8
	.cfi_restore s9
	.cfi_restore s10
	.cfi_restore s11
	addi	sp, sp, 448
	.cfi_def_cfa_offset 0
	ret
.Lfunc_end1:
	.size	_mlir_ciface_mhc_pre_split_mixes_fwd_kernel, .Lfunc_end1-_mlir_ciface_mhc_pre_split_mixes_fwd_kernel
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
