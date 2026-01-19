const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("Voting Contract", function () {
  let Voting, voting, owner, addr1;

  beforeEach(async function () {
    Voting = await ethers.getContractFactory("Voting");
    voting = await Voting.deploy();
    await voting.deployed();

    [owner, addr1] = await ethers.getSigners();
  });

  it("Should add candidates", async function () {
    await voting.addCandidate("Alice");
    await voting.addCandidate("Bob");

    const candidate1 = await voting.candidates(1);
    const candidate2 = await voting.candidates(2);

    expect(candidate1.name).to.equal("Alice");
    expect(candidate2.name).to.equal("Bob");
  });

  it("Should allow voting and prevent double voting", async function () {
    await voting.addCandidate("Alice");
    await voting.vote(1, { from: owner.address });

    const candidate1 = await voting.candidates(1);
    expect(candidate1.voteCount).to.equal(1);

    await expect(voting.vote(1, { from: owner.address })).to.be.revertedWith(
      "Already voted"
    );
  });
});
