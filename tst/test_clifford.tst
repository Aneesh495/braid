gap> START_TEST( "braid: clifford" );
gap> omega1 := SymplecticFormOmega( 1 );;
gap> IsBinarySymplecticMatrix( omega1 );
true
gap> omega2 := SymplecticFormOmega( 2 );;
gap> IsBinarySymplecticMatrix( omega2 );
true
gap> id4 := [ [ 1, 0, 0, 0 ], [ 0, 1, 0, 0 ], [ 0, 0, 1, 0 ], [ 0, 0, 0, 1 ] ];;
gap> IsBinarySymplecticMatrix( id4 );
true
gap> tab := StabilizerTableau( 2 );;
gap> ApplyHadamard( tab, 1 );;
gap> ApplyCNOT( tab, 1, 2 );;
gap> M := TableauToSymplecticMatrix( tab );;
gap> IsBinarySymplecticMatrix( M );
true
gap> Minv := SymplecticInverse( M );;
gap> IsBinarySymplecticMatrix( Minv );
true
gap> prod := MultiplySymplecticMatrices( M, Minv );;
gap> prod = id4;
true
gap> invertible_mat := [ [ 1, 1 ], [ 0, 1 ] ];;
gap> cnot_circuit := SynthesizeCNOTCircuit( invertible_mat );;
gap> Length( cnot_circuit ) >= 1;
true
gap> IsBinarySymplecticMatrix( [ [ 3, 0 ], [ 0, 1 ] ] );
false
gap> IsBinarySymplecticMatrix( [ [ -1, 0 ], [ 0, 1 ] ] );
false
gap> IsBinarySymplecticMatrix( [ ] );
false
gap> IsBinarySymplecticMatrix( [ [ 1, 0 ], [ 0 ] ] );
false
gap> IsBinarySymplecticMatrix( [ [ 1, 0 ], [ 0, 1, 0 ] ] );
false
gap> IsBinarySymplecticMatrix( [ [ 1, 0 ], [ 0, true ] ] );
false
gap> mats := List( [0..15], v -> [ [ v mod 2, QuoInt(v,2) mod 2 ], [ QuoInt(v,4) mod 2, QuoInt(v,8) mod 2 ] ] );;
gap> ForAll( mats, a -> IsBinarySymplecticMatrix(a) = ((a[1][1]*a[2][2]-a[1][2]*a[2][1]) mod 2 = 1) );
true
gap> Number( mats, IsBinarySymplecticMatrix );
6
gap> STOP_TEST( "test_clifford.tst", 10000 );
