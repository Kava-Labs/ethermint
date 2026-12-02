package eip712

import (
	"github.com/ethereum/go-ethereum/common/math"
	"github.com/ethereum/go-ethereum/signer/core/apitypes"
)

const (
	eip712String = "string"
	amountField  = "amount"
)

func getTypedDataDomain(chainID uint64) apitypes.TypedDataDomain {
	return apitypes.TypedDataDomain{
		Name:    "Kava Cosmos",
		Version: "1.0.0",
		ChainId: math.NewHexOrDecimal256(int64(chainID)),

		// Fields below are not used signature verification so they are
		// explicitly set empty to exclude them from the hash to be signed.

		// Salt in most cases is not used, other chains sometimes set the
		// chainID as the salt instead of using the chainId field and not
		// together.
		// Discussion on salt usage:
		// https://github.com/OpenZeppelin/openzeppelin-contracts/issues/4318
		Salt: "",

		// VerifyingContract is empty as there is no contract that is verifying
		// the signature. Signature verification is done in the ante handler.
		// Smart contracts that handle EIP712 signatures will include their own
		// address in the domain separator.
		VerifyingContract: "",
	}
}

func getRootTypes() apitypes.Types {
	return apitypes.Types{
		"EIP712Domain": {
			{
				Name: "name",
				Type: eip712String,
			},
			{
				Name: "version",
				Type: eip712String,
			},
			{
				Name: "chainId",
				Type: "uint256",
			},
		},
		"Tx": {
			{Name: "account_number", Type: eip712String},
			{Name: "chain_id", Type: eip712String},
			{Name: "fee", Type: "Fee"},
			{Name: "memo", Type: eip712String},
			{Name: "sequence", Type: eip712String},
			// Note timeout_height was removed because it was not getting filled with the legacyTx
			// {Name: "timeout_height", Type: eip712String},
		},
		"Fee": {
			{Name: amountField, Type: "Coin[]"},
			{Name: "gas", Type: eip712String},
		},
		"Coin": {
			{Name: "denom", Type: eip712String},
			{Name: amountField, Type: eip712String},
		},
	}
}
